"""Low-degree exact arithmetic and the typed menu. Lengths in micrometres."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product,combinations
from math import comb,isqrt
import json
D=Path(__file__).resolve().parent
O=F(0);A=F(1);H=F(1,2);R=F(1,4)
if not __debug__:raise RuntimeError('assertions required')
def need(x,s):
 if not x:raise ValueError(s)
def cast(x):
 if isinstance(x,list):return [cast(t)for t in x]
 if isinstance(x,dict):return {k:cast(t)for k,t in x.items()}
 if type(x)==str:
  try:return F(x)
  except ValueError:return x
 return x
def load(p):return cast(json.loads((D/p).read_text(encoding='utf8')))
def dump(p,t):(D/p).write_text(json.dumps(t,default=str,separators=(',',':')),encoding='utf8')
def vec(*x):
 a=list(map(F,x))
 while len(a)>1 and not a[-1]:a.pop()
 return tuple(a)
def plus(*ps):
 return vec(*(sum((p[i] for p in ps if i<len(p)),O) for i in range(max(map(len,ps)))))
def times(*ps):
 r=(A,)
 for p in ps:
  if type(p) in [int,F]:r=vec(*(x*p for x in r));continue
  t=[O]*(len(r)+len(p)-1)
  for j,x in enumerate(p):
   for i,y in enumerate(r):t[i+j]+=x*y
  r=vec(*t)
 return r
def minus(a,b):return plus(a,times(-1,b))
def ev(p,t):
 s=O
 for a in p[::-1]:s=s*t+a
 return s
def local(p,q):return tuple(x+(y-x)*t for (x,y),t in zip([p[:2],p[2:]],q))
def invert(p,q):return tuple((t-x)/(y-x)for (x,y),t in zip([p[:2],p[2:]],q))
def bern(deg,x):return [comb(deg,i)*x**i*(1-x)**(deg-i)for i in range(deg+1)]
def value(net,u,v):
 U,V=bern(4,F(u)),bern(3,F(v))
 coeff=[s*t for s,t in product(U,V)]
 need(len(net)==20 and all(len(z)==5 for z in net),'net shape')
 return tuple(sum((x*y for x,y in zip(col,coeff)),O)for col in zip(*net))
def B(t,s):return 4*t*(1-t)*s*(1-s)
def dis(q,K,w):return K*w*q/(1+(w-1)*q)
def limit(q,K,tau=5):return tau*(1-q)/(q*(K-tau))
def legal(X,Y,c,L):
 # Coordinates in [0,2]x[0,1]; concave top-right notch. Only exactly confirmed geometry.
 a,b,d=L
 if not(0<=X<=2 and 0<=Y<=1)or X>F(7,4)and Y>F(3,4):return False
 if (X-c)**2+(Y-H)**2<R*R:return False
 return not(a<X<a+2*d and b<Y<b+2*d and (X<a+d or Y<b+d))
def identify(rows):return sorted(set(tuple(r)for r in rows))
def root(x):
 if x<0:return None
 a,b=isqrt(x.numerator),isqrt(x.denominator)
 return F(a,b)if a*a==x.numerator and b*b==x.denominator else None
def line(a,b):
 return [vec(a[0],b[0]-a[0]),vec(a[1],b[1]-a[1]),vec(1)]
def arc(c,i):
 # Counterclockwise quarter circle with rational unit-circle parameter.
 e=[(1,0),(0,1),(-1,0),(0,-1)]
 a,b=e[i],e[(i+1)%4]
 return [vec(q+R*x,2*R*y,q-R*x)for q,x,y in zip((c,H),a,b)]+[vec(1,0,1)]
def endpoint(p,t):
 a,b,c=[ev(s,t)for s in p];return (a/c,b/c)
def trim_points(L):
 a,b,d=L
 return [(a,b),(a+2*d,b),(a+2*d,b+d),(a+d,b+d),(a+d,b+2*d),(a,b+2*d)]
def axis_cuts(p):
 a,b,c,d=p
 return min(a,b),max(a,b),min(c,d),max(c,d)
def peak(c):
 if c==H:return F(49,256)
 if c==F(3,8):return F(15,64)
 raise ValueError('hole model')
def prior(kind):
 a,b=F(4,5),F(8,5)
 if kind in ('cross','exact'):
  z=F(2) if kind=='cross'else 1+limit(peak(H),24)
  return [(a,z-a),(z-a,a)]
 if kind=='locked':return [(a,a),(b,b)]
 if kind=='opposite':return [(a,b),(b,a)]
 if kind=='product':return list(product((a,b),repeat=2))
 if kind=='safe':return [(a,a),(F(17,20),F(17,20))]
 if kind=='touch':return [(a,a),(A,A)]
 raise ValueError('coupling')
