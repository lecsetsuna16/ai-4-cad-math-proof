"""Dyadic input, exact collocation and public facts. No candidate surfaces or labels."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product,combinations
from math import prod,lcm,comb,isqrt,ceil,factorial
from pathlib import Path
import json,csv,gzip
P=Path(__file__).resolve().parent
def get(f):return json.loads((P/f).read_text(encoding='utf8'))
def load(f):return json.loads(gzip.decompress((P/f).read_bytes()))
def write(f,x):(P/f).write_text(json.dumps(x,default=str,indent=1)+'\n',encoding='utf8')
def table(f,rows):
 with (P/f).open('w',encoding='utf-8-sig',newline='')as fp:
  z=csv.DictWriter(fp,list(rows[0]));z.writeheader();z.writerows(rows)
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def mm(A,B):return [[dot(a,x) for x in zip(*B)]for a in A]
def solve(A,B):
 n=len(A);R=[[*a,*b]for a,b in zip(A,B,strict=True)]
 for i in range(n):
  k=next(k for k in range(i,n)if R[k][i]);R[k],R[i]=R[i],R[k]
  x=R[i][i];R[i]=[u/x for u in R[i]]
  for j in range(n):
   if j!=i and R[j][i]:
    s=R[j][i];R[j]=[a-s*b for a,b in zip(R[j],R[i])]
 return [a[n:] for a in R]
def inv(A):return solve(A,[[F(i==j) for j in range(len(A))]for i in range(len(A))])
def vec(A,x):return [dot(a,x)for a in A]
def bern(n,x):return [comb(n,i)*x**i*(1-x)**(n-i)for i in range(n+1)]
def poly(z,x):
 y=0
 for c in z[::-1]:y=y*x+c
 return y
def lag(nodes,x):return [prod((x-b)/(a-b)for b in nodes if a!=b)for a in nodes]
N=65536
oldU=[167,3835,16141,32768,49395,61701,65369]
U7=[1,4390,16384,32768,49152,61146,65535];P2=[30541,34995]
anchor=[(F(i,N),F(j,N))for j in P2 for i in U7]
G12=[0,1117,4390,9598,16384,24287,32768,41249,49152,55938,61146,64419,65536]
G20=[0,403,1604,3571,6258,9598,13507,17892,22642,27642,32768,37894,42894,47644,52029,55938,59278,61965,63932,65133,65536]
G31=[21,189,523,1020,1674,2480,3428,4509,5712,7024,8433,9923,11479,13086,14726,16384,18042,19682,21289,22845,24335,25744,27056,28259,29340,30288,31094,31748,32245,32579,32747]
def grids(side):return [[F(i+shift+32768*side,N)for i in G31]for shift in(-5,5)]
half=F(1,2);pad=F(1,1<<34);L=10**10
def uv(a):return tuple(F(x,N)for x in a)
def basis(data,x):
 d,n,per,K=data;K=[F(t)for t in K]
 t=K[d]+x*(K[-d-1]-K[d])
 i=next(i for i in range(d,len(K)-d-1)if (K[i]<=t<K[i+1] if x!=1 else K[i]<t==K[i+1]))
 v={i:F(1)}
 for s in range(1,d+1):
  a={}
  for j,y in v.items():
   k=(t-K[j])/(K[j+s]-K[j])
   a[j]=a.get(j,0)+y*k;a[j-1]=a.get(j-1,0)+y*(1-k)
  v=a
 r=[F(0)]*n
 for i,y in v.items():r[i%n]+=y
 assert min(r)>=0 and sum(r)==1
 return r
def lift(U,V):return [a*b for a in U for b in V]
def scale(R):
 d=lcm(*(x.denominator for x in R));return [int(d*x)for x in R],d
def mix(K,n,q):return [sum(b*k**j*(n-k)**(q-j) for j,b in enumerate(r))for r in K]
class Frame:
 def __init__(self,M):
  info=get('Frames-24.json')[str(M)];self.M=M;self.H=info['H']
  self.ug=info['G'][3];self.vg=info['G'][4]
  self.addr=list(map(uv,info['menu']));self.X=sorted({a for a,b in self.addr});self.Y=sorted({b for a,b in self.addr})
  self.s=[M*F(6,5)*r for r in [F(63,50),F(63,50),F(5000,3969)]]
  self.Q=[[p*t for p,t in zip((a+F(k%2,2),b+F(k%2,2),F(k,2)),self.s)]for a,b,k in info['G'][5]]
  self.D=[];self.lo=[];self.hi=[]
  for e,h in info['W'][2]:
   z=F(2)**(e-info['b']);v=z*(2**info['b']+h)
   self.D.append(v);self.lo.append(v-z/(2 if h else 4));self.hi.append(min(F(1),v+z/2))
  self.m=min(self.lo)
  assert len(self.D)==len(self.Q)==133 and all(len(set(self.D[i:i+19]))==1 for i in range(0,133,19))
  knots=list(map(F,self.vg[3]));k=knots[11]
  self.seam=(k-knots[10])/(knots[-11]-knots[10])
  self.bounds=[F(0),self.seam,F(1)]
  self.C=[self.chart(i)for i in range(2)]
  V=[self.v(v)for v in self.Y]
  self.J=[i for i in range(19)if i not in [7,13]]
  self.R=inv([[x[i]for i in self.J]for x in V])
  B=mm(self.R,[[-x[7],-x[13]]for x in V]);B.insert(7,[F(1),F(0)]);B.insert(13,[F(0),F(1)])
  self.K=B
  assert all(x==0 for r in mm(V,B)for x in r)and max(abs(x)for r in B for x in r)==1
  self.F=[mm(c,B)for c in self.C]
 def chart(self,k):
  a,b=self.bounds[k:k+2];x=[F(i,10) for i in range(11)]
  A=solve([bern(10,s)for s in x],[basis(self.vg,a+s*(b-a))for s in x])
  assert all(min(r)>=0 and sum(r)==1 for r in A)
  return A
 @lru_cache(None)
 def v(self,y):return basis(self.vg,y)
 @lru_cache(None)
 def k(self,y):return mm([self.v(y)],self.K)[0]
 def b(self,x,y):return lift(bern(6,x),self.v(y))
 def w(self,W,x,y):return dot(self.b(x,y),W)
 def value(self,X,W,x,y):
  r=self.b(x,y);a=[k*w for k,w in zip(r,W)];h=[k*w for k,w in zip(r,self.D)]
  return [dot(a,t)/sum(a)-dot(h,v)/sum(h)for t,v in zip(zip(*X),zip(*self.Q))]
 def norm(self):
  q=get('Frames-24.json')[str(self.M)]
  assert self.ug[:3]==[6,7,0]and self.vg[:3]==[10,19,1]
  assert len(set(self.ug[-1]))==2 and len(set(self.vg[-1]))==5
  assert all(len(set(self.vg[-1][a:b]))==1 for a,b in [(1,11),(11,20),(20,30)])
  assert half-pad<self.seam<half
  assert self.C[0][-1]==self.C[1][0]and self.C[0][0]==self.C[1][-1]
  wire,=q['T'][4]
  T=[[(F(a,c),F(b,c))for a,b,c in piece]for piece in wire];d=T[0][0][1]
  A=[(0,d),(1,d),(1,0),(1,1),(0,1),(0,0),(0,d)]
  assert -F(1,1000)<d<=0 and T==[A[i:i+2]for i in range(6)]
  assert set(product(self.X,self.Y))==set(self.addr)and len(self.addr)==289 and self.X==self.Y and len(self.Y)==17
  assert max(abs(a)for q in self.Q for a in q)+max(self.s)/2 < 51000000
  assert F(4,5)<self.m and max(self.D)<=1 and 60*51000000/(F(49,100)*self.m)<L
  assert all(11*pad<t<1-11*pad for t in self.X)
  assert half in self.X and all(b-a>F(19,1000)+pad for a,b in zip(self.X,self.X[1:]))
  assert set(F(i,N)for i in oldU)<=set(self.X)
  assert all(v in self.addr for v in (self.addr[q]for q,_ in self.H))
  return self
