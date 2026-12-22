"""Offline N15 audit only. Source pairs are supplied mathematical candidates,
not sensor responses. No optimizer, grading label or measured point selector."""
from fractions import Fraction as F
from math import isqrt,lcm,gcd,comb
from pathlib import Path
from itertools import product,combinations
import json,csv,sys
from Check21 import axis,read,Audit,report,encode as code21
from Replay21 import material,send,source
from Audit20 import check_geo,at,dec
from Opposite20 import tensor,encode
P=Path(__file__).resolve().parent
META=[('c4187',16650736010233,16650790983952,4990693384,5456484298),('51f76',69430077462146,69430119171493,8246549143,5024544968)]
def save(f,v): (P/f).write_text(json.dumps(v,ensure_ascii=False,indent=1,default=str)+'\n',encoding='utf8')
def readj(f):return json.loads((P/f).read_text(encoding='utf8'))
def csvout(f,rows):
 with (P/f).open('w',newline='',encoding='utf-8-sig')as fp:
  o=csv.DictWriter(fp,list(rows[0]));o.writeheader();o.writerows(rows)
def norm2(x):return sum(z*z for z in x)
def root(q,digits=9,up=False):
 w=10**digits;n=q.numerator*w*w;d=q.denominator;t=isqrt(n//d)
 if up and t*t*d<n:t+=1
 return str(t//w)+'.'+str(t%w).zfill(digits)
def nm(z):return tuple(round(x) for x in z)
def rows(defn,vals):
 return [[axisrow.get(i,F(0))for i in range(defn[1])] for axisrow in [axis(defn,v)for v in vals]]
def delta(g,z,base,u):
 A=at(g,u,*z)[0];B=at(g,u,*base)[0]
 return tuple((x-y)*10**6 for x,y in zip(A,B))
class Case:
 def __init__(self,meta):
  sig,a,b,x,y=meta
  U=read('Public-20');Z=read('Extra-21')
  h,=[i for i in Z if i.startswith(sig)];self.h=h
  j=self.j=U['jobs'][h];g=self.g=U['geo'][j['geom']]
  check_geo(j,g,h)
  B=Z[h]['B'];self.H=B['prefix']+[[B['i'],B['received']]]
  self.A=B['after']['anchor'];self.B=B['after']['rays'][0]['end']
  assert len(self.H)==5 and self.A[1]==self.B[1]
  self.Hs={i for i,r in self.H}
  self.original=[F(i,10**15)for i in [a,b]]
  self.Q=dec(j);self.M=j['t']*1000
  self.menu=g['addresses']
  self.X=sorted({u for u,v in self.menu});self.Y=sorted({v for u,v in self.menu})
  assert set(product(self.X,self.Y))==set(map(tuple,self.menu)) and len(self.menu)==289
  l,r,c,d=map(F,g['charts'][1][0]);self.uv=(l+(r-l)*F(x,10**10),c+(d-c)*F(y,10**10))
  self.wit=[z*65536 for z in self.uv]
  # Check an unambiguous interior with one winding inside this periodic trim convention.
  assert g['periodic']==[False,True]
  wire,=g['T'][4];edges=[[(F(a,c),F(b,c))for a,b,c in e]for e in wire]
  t=edges[0][0][1];corners=[(0,t),(1,t),(1,0),(1,1),(0,1),(0,0),(0,t)]
  assert -F(1,1000)<t<=0 and edges==[corners[i:i+2]for i in range(6)]
  assert all(F(1,1000)<r<1-F(1,1000)for r in self.uv)
  L=read('Ledger-21')['jobs'][h]
  assert [[s['ix'],s['y']]for s in L['B']['steps']]==self.H[:4]
  self.real={s['ix']:s['y']for a in L.values() for s in a['steps']}
  assert not j['D']
 def z(self,s):
  return [[a+s*(b-a)for a,b in zip(self.A[0],self.B[0])],self.A[1]]
 def physical(self,s):return material(self.j,self.z(s))
 def ok(self,Z):
  encode(self.j,*Z)
  for i,r in self.H:assert nm(delta(self.g,Z,self.Q,self.menu[i]))==tuple(r)
 def witness(self,Z):return delta(self.g,Z,self.Q,self.wit)
 def find(self,gap,shift=(0,0,0)):
  # Locate a strictly passing surface using a prescribed slack at the physical witness.
  v=[]
  for s in [F(0),F(1)]:
   X,W=self.physical(s);f,b=at(self.g,self.wit,X,W)
   _,base=at(self.g,self.wit,*self.Q)
   d=sum(w*z/p for w,z,p in zip(W,base,self.Q[1]))
   v.append([(x+y)*d for x,y in zip(self.witness((X,W)),shift)]+[d])
  def below(i,n):
   t=[(n-i)*a+i*b for a,b in zip(*v)]
   return norm2(t[:3])<=((self.M-gap)*t[3])**2
  lo=0;n=hi=10**19;assert below(0,n) and not below(n,n)
  while hi-lo>1:
   mid=(lo+hi)//2
   if below(mid,n):lo=mid
   else:hi=mid
  return F(lo,n)
def halves(T,axis):
 # de Casteljau half subdivision on the full product, not a sampled maximum.
 if axis:T=list(zip(*T))
 n=len(T)-1
 L=[];R=[];q=T
 for k in range(n,-1,-1):
  L.append([[x<<k for x in c]for c in q[0]])
  R.append([[x<<k for x in c]for c in q[-1]])
  q=[[[u+v for u,v in zip(a,b)]for a,b in zip(x,y)]for x,y in zip(q,q[1:])]
 R.reverse()
 if axis:return list(zip(*L)),list(zip(*R))
 return L,R
def envelope(C,Z,cap):
 # R,E are for absolute mm. Compare squares in nm without taking a floating sqrt.
 leaves=[];peak=F(0);cells=0
 nn=cap.numerator**2;dd=(10**6*cap.denominator)**2
 def branch(T,key):
  nonlocal peak,cells
  cells+=1
  assert len(key)<85 and cells<6000
  a=0;b=1
  for row in T:
   for w,x,y,z in row:
    assert w>0
    u=x*x+y*y+z*z
    if u*b>a*w*w:a=u;b=w*w
  if a*dd<=nn*b:
   leaves.append(key);peak=max(peak,F(a*10**12,b));return
  for i,H in enumerate(halves(T,(len(key)-1)%2)):branch(H,key+str(i))
 for i,(_,T) in enumerate(C.g['charts']):branch(tensor(T,*Z,*C.Q),str(i))
 return dict(upper_nm=root(peak,12,True),cells=cells,leaves=leaves,depth=max(map(len,leaves))-1)
def echelon(M):
 A=[list(map(F,r))for r in M];m=len(A);n=len(A[0]);piv=[]
 for i in range(n):
  a=len(piv);b=next((j for j in range(a,m) if A[j][i]),None)
  if b is None:continue
  A[b],A[a]=A[a],A[b];x=A[a][i];A[a]=[t/x for t in A[a]]
  for j in range(m):
   if j==a or not A[j][i]:continue
   A[j]=[t-A[j][i]*v for t,v in zip(A[j],A[a])]
  piv.append(i)
  if len(piv)==m:break
 ker=[]
 for i in range(n):
  if i not in piv:
   x=[F(0)]*n;x[i]=F(1)
   for k,j in enumerate(piv):x[j]=-A[k][i]
   assert all(sum(t*u for t,u in zip(x,row))==0 for row in M)
   ker.append(x)
 return piv,ker
def mvec(v,w):return sum(x*y for x,y in zip(v,w))
def kernels(C):
 j=C.j
 pu,ku=echelon(rows(j['G'][3],C.X));pv,k=echelon(rows(j['G'][4],C.Y))
 assert len(pu)==7 and len(pv)==17 and len(k)==2
 a,b=k
 def det(i,j):return a[i]*b[j]-b[i]*a[j]
 r,s=max(combinations(range(19),2),key=lambda z:abs(det(*z)))
 assert det(r,s)
 J=rows(j['G'][4],[C.wit[1]])[0]
 N=[]
 for l in range(19):
  c=[det(l,i)for i in range(19)]
  d=max(map(abs,c));assert d
  c=[x/d for x in c]
  if mvec(c,J)<0:c=[-x for x in c]
  assert c[l]==0 and mvec(c,J)>0
  N.append(c)
 return N,(r,s),J
