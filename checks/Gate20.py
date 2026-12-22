"""Deterministic sufficient tests in integer arithmetic. No labels or ground truth."""
from Select20 import F, math, product, defaultdict, basis, over
from collections import deque
from math import gcd,lcm,comb
Z=1<<30
K=378  # k in thousandths of tolerance
DIRECTIONS=tuple((i,j,k)for i,j,k in product(range(-1,2),repeat=3) if i*i+j*j+k*k in (1,3))
def form(p,j):
 # Product with the decoded denominator at a single measurement.
 X=j['X']; w=j['w'];W=sum(v*w[i][1] for i,v in p.items())
 A=[sum(v*w[i][1]*X[i][a]for i,v in p.items())for a in range(3)]
 return {i:[v*W*j['unit']*j['t'],*(v*1000*(W*x-y)for x,y in zip(X[i],A))]for i,v in p.items()}
def direction(x,r):return sum(a*t for a,t in zip(x,r))
def support(r):
 a,b,c=sorted(map(abs,r),reverse=True)
 return 2*a+b
def outer_ok(m,D,r=None):
 # max |z_j| <= m_j/D, position error is a (r/D)-scaled BCC hull
 if r is None:r=D
 x,y,z=sorted(m,reverse=True)
 return (1000**2*(x*x+y*y+z*z)+2000*K*r*(2*x+y)+5*K*K*r*r<=1000**2*D*D)
class Gate:
 def __init__(self,j,g):
  self.j=j; self.g=g
  self.vars={};self.e=[];self.group=[];self.lo0=[]
  for i,(l,m,h) in enumerate(j['w']):
   key=m if j['D'] else i
   if key not in self.vars:self.vars[key]=len(self.vars)
   self.group.append(self.vars[key])
   self.lo0.append(l*Z)
   self.e.append(m if j['D'] else 0)
  self.L=[0]*len(self.vars);self.H=self.L.copy()
  for i,(l,m,h) in enumerate(j['w']):
   k=self.group[i];self.L[k]=l*Z;self.H[k]=h*Z
   if j['D'] and m==j['wscale']:self.L[k]=self.H[k]
  self.orig=(self.L.copy(),self.H.copy())
  self.hist=[];self.cuts=[];self.data={};self.proofs={};self.t=1000*j['t']
 def state(self):return self.L,self.H
 def add(self,a,y):
  assert len(y)==3 and all(type(t)==int for t in y)
  assert a in self.g['addresses']
  Fm=form(basis(self.g,a),self.j)
  self.hist.append((a,y,Fm))
  for r in DIRECTIONS:
   # 2*t times the upper admissible projection of weight-only motion
   c=2*direction(y,r)+sum(map(abs,r))+2*self.t*K*support(r)//1000
   h=defaultdict(int);b=0
   for i,(d,*v)in Fm.items():
    coef=2*self.t*direction(v,r)-c*d
    h[self.group[i]]+=coef
    b+=self.e[i]*abs(coef)
   self.cuts.append((h,b))
  return self.tighten()
 def tighten(self):
  for _ in range(8):
   changed=False
   for a,b in self.cuts:
    margin=b-sum(t*(self.L[k] if t>0 else self.H[k]) for k,t in a.items())
    if margin<0:return False
    for k,t in a.items():
     if t>0:
      hi=self.L[k]+(margin+t-1)//t
      if hi<self.H[k]:self.H[k]=hi;changed=True
     if t<0:
      lo=self.H[k]-(margin-t-1)//(-t)
      if self.L[k]<lo:self.L[k]=lo;changed=True
   if not changed:break
  return True
 def make(self,c):
  # exact N*W0-N0*W in units of tau. Linked original variables stay linked.
  if c in self.data:return self.data[c]
  T=self.g['charts'][c][1];X=self.j['X'];w=self.j['w']
  m,n=len(T)-1,len(T[0])-1
  M,N=2*m+1,2*n+1
  den=lcm(*(comb(2*m,i)for i in range(M)))*lcm(*(comb(2*n,i) for i in range(N)))
  grid=[]
  for u,r in enumerate(T):
   for v,terms in enumerate(r):
    B=sum(w[k][1]*t for k,t in terms)
    A=[sum(w[k][1]*t*X[k][a] for k,t in terms)for a in range(3)]
    grid.append((u,v,terms,B,A))
  out=[{}for i in range(M*N)]
  for i,l,terms,_,_ in grid:
   for ii,ll,_,B,A in grid:
    f=out[(i+ii)*N+l+ll]
    for k,t in terms:
     d=f.setdefault(k,[0,0,0,0])
     d[0]+=t*B
     for a in range(3):d[1+a]+=t*(X[k][a]*B-A[a])
  unit=self.j['unit']*self.j['t']
  for ix,f in enumerate(out):
   u,v=divmod(ix,N)
   s=den//(comb(M-1,u)*comb(N-1,v))
   for k,(a,x,y,z)in f.items():f[k]=[unit*a*s,1000*x*s,1000*y*s,1000*z*s]
  self.data[c]=(M,N,out)
  return M,N,out
 def center(self,f):
  # Each dimension of the returned tensor is a polynomial coefficient.
  # Group-summed signed response, denominator lower bound and conservative
  # per-control group remainder. Nonnegative blending preserves this bound.
  d=0;r=defaultdict(lambda:[0,0,0]);e=[0,0,0]
  for i,(a,x,y,z)in f.items():
   k=self.group[i];s=self.e[i]
   d+=a*max(self.lo0[i],self.L[k]-s)
   v=r[k];v[0]+=x;v[1]+=y;v[2]+=z
   if s:e[0]+=abs(x)*s;e[1]+=abs(y)*s;e[2]+=abs(z)*s
  assert d>0
  return d,r,e
 def comp(self,f):
  d,r,e=self.center(f)
  m=[0,0,0];b=[2*x for x in e]
  for k,w in r.items():
   x=self.L[k]+self.H[k];y=self.H[k]-self.L[k]
   for a,t in enumerate(w):
    m[a]+=t*x;b[a]+=abs(t)*y
  return outer_ok([abs(x)+a for a,x in zip(b,m)],2*d)
 def leaf(self,M,N,H,depth):
  # An unproven endpoint is unchanged by bisection. Return unresolved directly.
  corners=list(dict.fromkeys([0,len(H)-1,N-1,len(H)-N]))
  for i in corners:
   if not self.comp(H[i]):return 'corner',i
  for i,f in enumerate(H):
   if i not in corners and not self.comp(f):return 'split',i
  return 'ok',0
 def prove(self,cap=16):
  cert=[]; used=0
  for c in range(len(self.g['charts'])):
   M,N,B=self.make(c)
   queue=deque([('',B)])
   while queue:
    path,T=queue.popleft()
    t,i=self.leaf(M,N,T,len(path))
    if t=='ok':cert.append([c,path]);continue
    if t=='corner' or used>=cap or len(path)>=10:
     return dict(ok=False,reason=t,block=[c,path,i],splits=used,passed=len(cert))
    for b,G in enumerate(halve(M,N,T,len(path)%2)):queue.append((path+str(b),G))
    used+=1
  return dict(ok=True,cover=cert,splits=used)
def blend(a,b):
 out={k:v[:]for k,v in a.items()}
 for k,t in b.items():
  if k in out:out[k]=[x+y for x,y in zip(out[k],t)]
  else:out[k]=t[:]
 return out
def halve(M,N,r,axis):
 a,b=([None]*len(r)for _ in range(2))
 lines=[list(range(i,len(r),N))for i in range(N)]if axis==0 else [list(range(i*N,(i+1)*N))for i in range(M)]
 for L in lines:
  R=[r[i]for i in L]
  for j in range(len(L)):
   k=len(L)-j-1
   for f,d,h in ((R[0],a,L[j]),(R[-1],b,L[k])):
    d[h]={i:[z<<k for z in q]for i,q in f.items()}
   R=[blend(x,y) for x,y in zip(R,R[1:])]
 return a,b
