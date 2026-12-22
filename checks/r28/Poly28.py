"""Small exact two-variable polynomial and row-space utilities. No CAS or external inputs."""
from fractions import Fraction as F
from itertools import product,combinations
from math import comb,prod,ceil,gcd
from pathlib import Path
from functools import lru_cache
import json
D=Path(__file__).resolve().parent
def get(n):return json.loads((D/n).read_text(encoding="utf8"))
def dump(n,o):(D/n).write_text(json.dumps(o,default=str,indent=1)+'\n',encoding='utf8')
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def eye(n):return [[F(i==j)for j in range(n)]for i in range(n)]
def rref(M,k=None):
 R=[list(map(F,x))for x in M];p=[]
 for i in range(len(R[0])if k is None else k):
  j=next((j for j in range(len(p),len(R))if R[j][i]),None)
  if j==None:continue
  s=len(p);R[s],R[j]=R[j],R[s];q=R[s][i]
  R[s]=[x/q for x in R[s]];p.append(i)
  for z,row in enumerate(R):
   if z!=s and row[i]:R[z]=[x-row[i]*y for x,y in zip(row,R[s])]
 return R,p
def inv(M):
 n=len(M);a,p=rref([list(r)+s for r,s in zip(M,eye(n))],n)
 if len(p)!=n:raise ValueError('singular')
 return [r[n:]for r in a]
def null(M):
 a,p=rref(M);n=len(M[0]);R=[]
 for t in range(n):
  if t in p:continue
  z=eye(n)[t]
  for j,h in enumerate(p):z[h]=-a[j][t]
  R.append(z)
 return R
def pc(t):return {(0,0):F(t)}if t else {}
def read(s):return {(i,j):F(t)for i,j,t in s}
def packed(f):return [[i,j,v]for (i,j),v in sorted(f.items())]
u={(1,0):F(1)};v={(0,1):F(1)}
def add(*polys):
 out={}
 for x in polys:
  for h,y in x.items():out[h]=out.get(h,0)+y
 return {a:b for a,b in out.items()if b}
def sc(f,t):return {a:b*t for a,b in f.items()if t and b}
def sub(f,g):return add(f,sc(g,-1))
def mul(f,g):
 a={}
 for (i,j),x in f.items():
  for (k,l),y in g.items():a[i+k,j+l]=a.get((i+k,j+l),0)+x*y
 return {k:t for k,t in a.items()if t}
def power(f,k):
 r=pc(1)
 for _ in range(k):r=mul(r,f)
 return r
def lin(forms,weights):return add(*(sc(p,x)for p,x in zip(forms,weights,strict=True)))
def val(f,x,y):return sum(c*x**i*y**j for (i,j),c in f.items())
def deg(f,axis):return max([k[axis]for k in f]+[0])
def der(p,t=0):
 return {(i-1,j)if not t else (i,j-1):b*(i if not t else j)for(i,j),b in p.items()if (i if not t else j)}
def subxy(f,a,b):
 X=[power(a,i)for i in range(deg(f,0)+1)]
 Y=[power(b,j)for j in range(deg(f,1)+1)]
 return add(*(sc(mul(X[i],Y[j]),q)for(i,j),q in f.items()))
def line(f,A,B):return subxy(f,*[add(pc(x),sc(u,y-x))for x,y in zip(A,B)])
def bern(f,d,e):
 return [sum(c*F(comb(a,i)*comb(b,j),comb(d,i)*comb(e,j))for(i,j),c in f.items()if i<=a and j<=b)for a,b in product(range(d+1),range(e+1))]
def ratio(f,g):
 d=max(deg(f,0),deg(g,0));e=max(deg(f,1),deg(g,1))
 a,b=bern(f,d,e),bern(g,d,e)
 if min(b)<=0:raise ValueError('denominator')
 V=[x/y for x,y in zip(a,b)]
 return min(V),max(V)
def magnitude(f,g):return max(map(abs,ratio(f,g)))
def coef(f,i,j):return f.get((i,j),F(0))
def linv(f):return tuple({(i,0):x for(i,j),x in f.items()if j==h}for h in range(deg(f,1)+1))
def array(polys):return [[p.get(k,0)for p in polys]for k in sorted(set().union(*(set(m)for m in polys)))]
def xyzbox(cells):return list(product(*cells))
