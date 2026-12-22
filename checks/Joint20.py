"""Second-stage certificate. Sparse signed combinations of measured vector equations."""
from Transfer20 import *
from itertools import combinations
import numpy as np
class Joint(Transfer):
 def propose(self,f):
  # Target the largest overlapping influences. This stage proposes only.
  S=list(sorted(set(f).union(*(set(z) for _,_,z in self.hist))))
  w=self.v;D=self.normd(f)
  X=np.array([float(F(f[k][0]*w[k],D))if k in f else 0. for k in S])
  Y=[];V=[]
  for a,y,Q in self.hist:
   m=self.normd(Q)
   Y.append([float(F(Q[k][0]*w[k],m))if k in Q else 0. for k in S])
   V.append([y,Q,m])
  Y=np.array(Y)
  if not len(Y):return
  for i,j in combinations(range(len(Y)),2):
   y,z=Y[i],Y[j]
   order=np.argsort(-np.maximum(y,z)*np.minimum(1,X*10+0.01),kind='stable')[:10]
   for s,t in combinations(order,2):
    d=y[s]*z[t]-y[t]*z[s]
    if abs(d)<1e-10:continue
    a=(X[s]*z[t]-X[t]*z[s])/d;b=(y[s]*X[t]-y[t]*X[s])/d
    if not 1e-6<abs(a)<128 or not 1e-6<abs(b)<128:continue
    if np.abs(X-a*y-b*z).sum()>1.45:continue
    yield [(i,round(a*65536)),(j,round(b*65536))]
 def pair(self,f,L):
  # Signed cancellation. All arithmetic from this line onward is exact.
  scale=self.normd(f);A=[]
  for k,l in L:
   _,y,Q=self.hist[k]
   A.append((y,Q,F(scale*l,65536*self.normd(Q))))
  c=lcm(*(z.denominator for _,_,z in A));u=c*2*self.t
  V={i:[u*d,u*d,u*x,u*y,u*z,0]for i,(d,x,y,z)in f.items()}
  for y,Q,z in A:
   n=int(c*z)
   for i,(d,*x)in Q.items():
    a=V.setdefault(i,[0]*6)
    a[1]-=2*self.t*n*d
    for k in range(3):a[k+2]+=2*n*(d*y[k]-self.t*x[k])
    a[-1]+=abs(n)*d
  return self.test_end(V)if self.verts else self.test_box(V)
 def comp(self,f):
  if super().comp(f):return True
  if not self.trial or not self.verts or len(self.hist)<2:return False
  for i,L in enumerate(self.propose(f)):
   if i>=50:break
   if self.pair(f,L):
    self.trace.append(['pair',L]);self.joint+=1
    return True
  return False
 def prove(self,cap=96,trial=True):
  self.joint=0
  out=super().prove(cap,trial);out['joint']=self.joint
  return out
