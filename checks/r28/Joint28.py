"""Stand-alone receiver: coefficient-space halfspace intersection only.
It reconstructs the physical position independently of the generator or policy.
Conservative closed bins. Same-source, authenticated packets are required."""
from fractions import Fraction as F
from itertools import product,combinations
from math import gcd,lcm
from pathlib import Path
from functools import lru_cache
import json,sys
D=Path(__file__).resolve().parent
G=F(1,10**7);Q=1<<34;N=32768
if not __debug__:raise ValueError('assertions required')
def load(p):return json.loads((D/p).read_text(encoding='utf8'))
pub=load('R28_public.json')
plans=load('Plans-28.json')
def value(poly,x,y):return sum(F(t)*x**i*y**j for i,j,t in poly)
def roundrat(x):
 d,r=divmod(x.numerator,x.denominator)
 return d+int(r*2>x.denominator or r*2==x.denominator and d%2)
@lru_cache(None)
def point(name,i,j):
 P=plans[name]['winner']
 K=P['K'];r=j-i;z=F(i)+F(P['shift'],K)*r
 assert 0<i<N and 0<j<N and abs(r)<=K//2 and abs(r)<=z<=N-abs(r)
 C=P['centers']
 assert any(c['I']<=z<=c['I']+c['C']for c in P['bands'])
 for (l,a),(h,b)in zip(C,C[1:]):
  if l<=z<=h:
   U,V=[(F(s)*(h-z)+F(t)*(z-l))/(h-l)for s,t in zip(a,b)]
   w=F(r,N)*F(P['beta'])
   u,v=[F(roundrat(x*Q),Q)for x in [U-2*w/5,V+3*w/5]]
   assert 0<u<1 and u/4<=v<1
   return u,v
 raise ValueError('not a measured address')
def box(name):
 return [F(1,10),F(1,100),F(1,10)] if name=='B' else [F(1,400)]*4
def target(name):return [1,2,1]if name=='B' else [1]*4
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
@lru_cache(None)
def terms(name,i,j):
 u,v=point(name,i,j)
 if name=='B':return 3*u+2*v,(u,u*(u+v),v)
 d=value(pub['denominator'],u,v)
 return value(pub['base'],u,v)/d,tuple(value(col,u,v)/d for col in pub['columns'][name])
def det(M):
 if len(M)==1:return M[0][0]
 if len(M)==2:return M[0][0]*M[1][1]-M[0][1]*M[1][0]
 if len(M)==3:
  (a,b,c),(d,e,f),(g,h,i)=M
  return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
 return sum(q*(-1)**k*det([r[:k]+r[k+1:]for r in M[1:]])for k,q in enumerate(M[0])if q)
def strip(name,rows):
 widths=box(name);d=len(widths);cuts=[]
 for i,w in enumerate(widths):
  for r in [-1,1]:
   cuts.append(([r*w.denominator*int(i==k)for k in range(d)],w.numerator))
 for i,j,r in rows:
  assert len(r)==3 and r[1:]==[0,0]
  b,a=terms(name,i,j)
  radius=dot(list(map(abs,a)),widths)
  L=lcm(2,b.denominator,*(x.denominator for x in a))
  for sign in (1,-1):
   c=F(1,2)+sign*(r[0]-b)
   if c>=radius:continue
   cuts.append(([int(L*x)*sign for x in a],int(L*c)))
 return cuts
def vertex_bounds(name,rows):
 d=len(box(name));cuts=strip(name,rows);c=target(name)
 lo=hi=None
 for chosen in combinations(cuts,d):
  M,r=zip(*chosen);w=det(M)
  if not w:continue
  v=[det([row[:j]+[t]+row[j+1:]for row,t in chosen])for j in range(d)]
  if w<0:w=-w;v=[-t for t in v]
  if not all(dot(f,v)<=z*w for f,z in cuts):continue
  val=F(dot(c,v),w)
  if lo==None:lo=hi=val
  lo=min(lo,val);hi=max(hi,val)
 return (lo,hi)if lo!=None else None
def decisions(t):
 if t==None:return ['conflict']
 l,h=t
 return [a for a,b in [('pass',h<=0),('fail',l>0),('review',l>-G and h<G)]if b]or['unresolved']
if __name__=='__main__':
 for z in load(sys.argv[1]if len(sys.argv)>1 else 'Packets-28.json'):
  b=vertex_bounds(z['name'],z['packet'])
  print(z['name'],decisions(b),None if not b else [float(x+5) for x in b])
