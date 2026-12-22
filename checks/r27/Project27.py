"""A. A fixed precompiled map and a receiver using only the parameter box and paid answers.
Queries for the second direction are chosen using two exact polygon predicates."""
from fractions import Fraction as F
from functools import lru_cache
from math import ceil
B=30;N=8192;C=7168;R=512;S=C*C;G=F(1,10**7)
def uv(i,j):
 assert R<=i<=N-R and R<=j<=N-R
 return tuple(F(round((1<<B)*F(l*S+w*((a-R)*C+b-R),100*S)),1<<B)
     for l,w,a,b in [(17,15,i,j),(68,22,j,i)])
def addr(k,h):
 a,b=divmod(k,C)
 return (a+R,b+R)if h==0 else (b+R,a+R)
def matrix(i,j):
 u,v=uv(i,j);assert v>=u/4
 return [(u*(312-12*u)/325,-u*(91+34*u)/325),(v*(91+34*v)/325,v*(312-12*v)/325)]
def clip(poly,a,b,t):
 if not poly:return []
 r=[]
 P=poly[-1];s=a*P[0]+b*P[1]-t
 for Q in poly:
  y=a*Q[0]+b*Q[1]-t
  if s*y<0:r.append(tuple((s*q-y*p)/(s-y)for p,q in zip(P,Q)))
  if y<=0:r.append(Q)
  P=Q;s=y
 return r
def interval(poly):
 assert poly
 e=[x*x+y*y for x,y in poly]
 lo=min(e);hi=max(e)
 for P,Q in zip(poly,poly[1:]+poly[:1]):
  a,b=Q[0]-P[0],Q[1]-P[1];z=a*a+b*b
  t=-P[0]*a-P[1]*b
  if 0<t<z:lo=min(lo,P[0]**2+P[1]**2-t*t/z)
 return lo,hi
def status(P):
 lo,hi=interval(P)
 return 'pass' if hi<=25 else 'fail'if lo>25 else 'review'if lo>(5-G)**2 and hi<(5+G)**2 else 'open'
def box():return [(F(x),F(y))for x,y in [(3,3),(4,3),(4,4),(3,4)]]
def read_A(rows):
 P=box()
 for i,j,r in rows:
  assert r[1]==0
  for (a,b),v in zip(matrix(i,j),r[::2]):
   P=clip(clip(P,a,b,v+F(1,2)),-a,-b,F(1,2)-v)
 return status(P)if P else 'conflict'
def ask_A(oracle):
 memo={};calls=[]
 def get(i,j,roundno):
  if (i,j)not in memo:
   v=oracle(i,j);memo[i,j]=v;calls.append([roundno,i,j,v])
  return memo[i,j]
 l,r=0,S;depth=0
 while l+1<r:
  k=(l+r)//2;depth+=1
  if get(*addr(k,0),depth)[0]>=1:r=k
  else:l=k
 P=box();used=[]
 def keep(q):
  if q not in used:used.append(q)
 for k,sign in [(l,1),(r,-1)]:
  i,j=addr(k,0);a,b=matrix(i,j)[0]
  P=clip(P,sign*a,sign*b,F(sign,2))
  if (i,j)in memo:keep((i,j))
 def finish():
  z=[[*q,memo[q]]for q in used];decision=read_A(z)
  assert decision in ['pass','fail','review']and len(z)<=4 and len(calls)<=28
  return decision,calls,z
 if status(P)!='open':return finish()
 def edge(fail):
  low,high=0,S
  while low+1<high:
   k=(low+high)//2
   a,b=matrix(*addr(k,1))[1]
   if fail:
    V=clip(P,-a,-b,F(-7,2));yes=not V or interval(V)[0]>25
   else:
    V=clip(P,a,b,F(7,2));yes=V and interval(V)[1]>25
   if yes:low=k
   else:high=k
  return low if fail else high
 a,b=edge(True),edge(False)
 for k in ([a]if a>=b else [a,b]):
  if 0<k<S:
   q=addr(k,1);get(*q,depth+1);keep(q)
 return finish()
def cost_bound():
 h=F(15,100*S)+F(1,1<<30);k=F(22,100*S)+F(1,1<<30)
 v=F(121,100)*((3*h/(F(17,100)-F(1,1<<31)))**2+(F(1788,325)*k/(F(68,100)-F(1,1<<31)))**2)
 assert v<G*G
 return v
