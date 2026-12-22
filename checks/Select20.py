"""Public selection and arithmetic. Inputs are decoded packet, allowed addresses and returned readings only."""
from fractions import Fraction as F
import json,gzip,math
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from itertools import product
import numpy as np
P=Path(__file__).resolve().parent
def load(n='Public'):
 return json.load(gzip.open(P/(n+'-20.json.gz'),'rt',encoding='utf8'))
def dump(n,o):
 (P/(n+'-20.json.gz')).write_bytes(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
def over(q,t):return sum(max(0,2*abs(x)-1)**2 for x in q)>(2000*t)**2
def normrow(T,u,v):
 # extraction in T already includes binomial coefficients
 def vec(r,d):return [r.numerator**j*(r.denominator-r.numerator)**(d-j)for j in range(d+1)]
 X=vec(u,len(T)-1);Y=vec(v,len(T[0])-1)
 B=defaultdict(int)
 for i,x in enumerate(X):
  for j,y in enumerate(Y):
   if x*y:
    for k,a in T[i][j]:B[k]+=a*x*y
 g=math.gcd(*B.values())
 return {k:a//g for k,a in B.items() if a}
def basis(geo,q):
 u,v=[F(x,65536)for x in q]
 for rect,T in geo['charts']:
  a,b,c,d=map(F,rect)
  if a<=u<=b and c<=v<=d:return normrow(T,(u-a)/(b-a),(v-c)/(d-c))
 raise ValueError(q)
def phi(geo,n):
 rows=[]
 for q in geo['addresses']:
  r=basis(geo,q);s=sum(r.values());a=np.zeros(n)
  for i,v in r.items():a[i]=float(F(v,s))
  rows.append(a)
 return np.stack(rows)
def tiechoose(score,used):
 ix=np.flatnonzero(~used)
 m=max(np.max(np.abs(score[ix])),1.e-100)
 return int(ix[np.rint(score[ix]*(1.e10/m)).argmax()])
class Select:
 def __init__(self,j,g,ph):
  self.addr=g['addresses'];self.ph=ph;self.D=j['D']
  self.x=np.asarray(j['X'],float)/j['unit']
  L,w,H=(np.asarray(j['w'],float)/j['wscale']).T
  D=ph@w
  A=self.A=ph*w/D[:,None]
  V=self.x[None,:,:]-(A@self.x)[:,None,:]
  # Same public linearization, units, ridge and tie-breaking as tied_predict.
  size=np.array([1.26,1.26,5000/3969])*j['t']*1.2/1000
  pos=A[:,None,:,None]*np.diag(size/math.sqrt(12))[None,:,None,:]
  J=[pos.reshape(len(A),3,-1)]
  bare=V.transpose(0,2,1)*(A/w)[:,None,:]
  weight=bare*((H-L)/math.sqrt(12))
  if self.D:
   scale=w/(1<<30); ix=defaultdict(list)
   for k,v in enumerate(w):ix[v].append(k)
   for v,ii in ix.items():
    if v==1:scale[ii]=np.minimum(H[ii]-L[ii],1/(1<<30))/math.sqrt(12)
    else:J.append(weight[:,:,ii].sum(2)[:,:,None])
   J.append(bare*scale)
  else:J.append(weight)
  self.J=np.concatenate(J,2).reshape(3*len(A),-1)
  self.mu=np.zeros(len(self.J));self.diag=(self.J**2).sum(1)
  self.ridge=max(1e-20,1e-8*np.max(self.diag))
  self.hist=[];self.L=None;self.used=np.zeros(len(A),bool)
  self.signal=np.sqrt((weight**2).sum(axis=1))
 def add(self,k,reply):
  assert not self.used[k]
  self.used[k]=True
  self.hist.append(k)
  J=self.J;sl=slice(k*3,k*3+3);block=J@J[sl].T
  if self.L is not None:block-=self.L@self.L[sl].T
  r=np.linalg.cholesky((block[sl]+block[sl].T)/2+self.ridge*np.eye(3))
  W=np.linalg.solve(r,block.T).T
  self.mu+=W@np.linalg.solve(r,np.asarray(reply)/1e6-self.mu[sl])
  self.diag-=np.einsum('ij,ij->i',W,W)
  self.L=W if self.L is None else np.concatenate([self.L,W],axis=1)
 def pick(self,rule='A'):
  if rule!='A' and not self.D and len(self.hist)>=2:
   M=self.ph[self.hist]
   invisible=M.max(0)==0
   if invisible.any():
    score=self.signal[:,invisible].sum(1)
    # Prefer positions with effective mass on previously unseen support.
    if score.max()>1e-15:
     return tiechoose(score,self.used),'support'
  return tiechoose((self.diag+self.mu**2).reshape(-1,3).sum(1),self.used),'prediction'
