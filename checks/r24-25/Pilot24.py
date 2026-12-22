"""Visible data processing. No source coordinates, future answers or case lookup.
Pilot interpolation uses exact weight data supplied at initialization."""
from Grid24 import *
def join(a,b):return [[*x,*y]for x,y in zip(a,b)]
def cardinal(c,vpair):
 return mm(c.K,inv([c.k(i)for i in vpair]))
def univar(d,n):
 t,z=d.numerator,d.denominator
 return [comb(n,i)*t**i*(z-t)**(n-i)for i in range(n+1)]
class Surface:
 # N/W, where N and W are plain tensor splines on physical columns.
 def __init__(self,c,W,Numer):
  self.c=c;self.W=W;self.A=Numer
  self.fields=[]
  for s in range(2):
   h=[]
   for i in range(7):
    o=i*19
    h.extend(mm(c.C[s],[[W[k],*Numer[k]]for k in range(o,o+19)]))
   d=lcm(*(x.denominator for t in h for x in t))
   self.fields.append([[int(x*d)for x in row]for row in h])
 @lru_cache(maxsize=1024)
 def eval(self,u,v):
  s=int(v>=self.c.seam);a,b=self.c.bounds[s:s+2]
  f=lift(univar(u,6),univar((v-a)/(b-a),10))
  z=[dot(f,y)for y in zip(*self.fields[s])]
  assert z[0]>0
  return [F(i,z[0])for i in z[1:]]
def actual(c,W,X):
 return Surface(c,W,[[x*w for x in row]for w,row in zip(W,X)])
def reference(c):return actual(c,c.D,c.Q)
def displacement(S,S0,q):return [a-b for a,b in zip(S.eval(*q),S0.eval(*q))]
def fit(c,W,free,returned,S0):
 A={}
 for q,ans in [*free.items(),*zip(anchor,returned)]:
  u,v=q
  if v in c.Y and u not in (F(x,N)for x in oldU):continue
  w=c.w(W,u,v);A[q]=[(x+y)*w for x,y in zip(S0.eval(*q),ans)]
 def cols(x,y):
  return solve([bern(6,s)for s in x],[[a for t in y for a in A[s,t]]for s in x])
 ys=[F(t,N)for t in P2]
 pre=cols([F(t,N)for t in oldU],c.Y)
 obs=cols([F(t,N)for t in U7],ys)
 b=cardinal(c,ys)
 Z=[]
 for r,t in zip(pre,obs):
  tmp=mm(c.R,[r[i:i+3]for i in range(0,len(r),3)])
  tmp.insert(7,[F(0)]*3);tmp.insert(13,[F(0)]*3)
  miss=[[x-y for x,y in zip(t[3*i:3*i+3],q)]for i,q in enumerate(mm([c.v(y)for y in ys],tmp))]
  Z.extend(join0(tmp,mm(b,miss)))
 return Surface(c,W,Z)
def join0(A,B):return [[s+t for s,t in zip(a,b)]for a,b in zip(A,B)]
class Pilot:
 def __init__(self,c,W,old,reported):
  self.c=c;self.W=W;self.r=reported
  assert len(old)==289 and len(reported)==14
  for i,r in c.H:assert [round(x)for x in old[i]]==r
  self.old=dict(zip(c.addr,old))
  self.S0=reference(c)
  self.S=fit(c,W,self.old,reported,self.S0)
  self.Ua=[F(i,N)for i in U7]
  self.G=cardinal(c,[F(t,N)for t in P2])
  self.Wa=[c.w(W,*q)for q in anchor]
  assert all(self.pred(q)==d for q,d in zip(anchor,reported))
  # Validate consistency of all old values, including the 10 unused u lines.
  assert all(self.pred(q)==d for q,d in self.old.items())
 @lru_cache(maxsize=1024)
 def pred(self,q):return displacement(self.S,self.S0,q)
 @lru_cache(maxsize=1024)
 def leverage(self,q):
  u,v=q;w=self.c.w(self.W,u,v)
  x=lag(self.Ua,u);y=mm([self.c.v(v)],self.G)[0]
  return [s*t/w for s,t in zip(lift(y,x),self.Wa)]
class Session:
 def __init__(self,c,old,oracle,p):
  self.log=[];self.p=p;self.oracle=oracle;self.memo=dict(zip(c.addr,[[round(x)for x in r]for r in old]))
 def ask(self,q,stage,roundno):
  assert all(0<t<1 and (1<<self.p)%t.denominator==0 for t in q)
  if q not in self.memo:
   d=self.oracle(q)
   assert len(d)==3 and all(isinstance(a,int)and -2**27<=a<2**27 for a in d)
   self.log.append([stage,roundno,*q,d]);self.memo[q]=d
  return self.memo[q]
def start(c,W,old,oracle,p):
 s=Session(c,old,oracle,p)
 f=Pilot(c,W,old,[s.ask(q,'pilot',1)for q in anchor])
 return f,s
