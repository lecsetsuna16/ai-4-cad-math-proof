"""Synthetic-family receiver. No truth, file keys, previous solutions or scientific packages.
All real algebraic operations take place in Q(sqrt(2)). Only measurements count as queries."""
from fractions import Fraction as F
from math import isqrt
from itertools import combinations
from functools import total_ordering
import json
from pathlib import Path
@total_ordering
class Quad:
 __slots__=('a','b')
 def __init__(self,a=0,b=0):self.a,self.b=F(a),F(b)
 def __add__(self,y):
  y=Q(y);return Quad(self.a+y.a,self.b+y.b)
 __radd__=__add__
 def __neg__(self):return Quad(-self.a,-self.b)
 def __sub__(self,y):return self+-Q(y)
 def __rsub__(self,y):return -self+y
 def __mul__(self,y):
  y=Q(y);return Quad(self.a*y.a+2*self.b*y.b,self.a*y.b+self.b*y.a)
 __rmul__=__mul__
 def __truediv__(self,y):
  y=Q(y);n=y.a*y.a-2*y.b*y.b
  return self*Quad(y.a/n,-y.b/n)
 def __rtruediv__(self,y):return Q(y)/self
 def __eq__(self,y):
  if not isinstance(y,(Quad,int,F)):return False
  y=Q(y);return self.a==y.a and self.b==y.b
 def __lt__(self,y):
  v=self-Q(y);a,b=v.a,v.b
  if b>=0:return a<0 and a*a>2*b*b
  return a<=0 or a*a<2*b*b
 def __abs__(self):return -self if self<0 else self
 def __floor__(self):
  d=self.a.denominator*self.b.denominator
  x=int(self.a*d);z=int(self.b*d);e=isqrt(2*z*z)
  return (x+e if z>=0 else x-e-1)//d
 def __round__(self):
  n=self.__floor__();v=self-n
  return n+int(v>F(1,2) or v==F(1,2)and n%2==1)
 def __str__(self):return str(self.a)if not self.b else '('+str(self.a)+')+('+str(self.b)+')*sqrt2'
def Q(x):return x if isinstance(x,Quad) else Quad(x)
alpha=Quad(-1,1)
def field(kind,u,v):
 if kind=='axis':return u
 if kind=='rechart':
  if 2*u<1:return u*(8+2*v*v)/9
  if 16*u<=15:return (8*u+v*v)/9
  return 1-(1-u)*(24-16*v*v)/9
 if kind=='rational':return (13860*u+5741*v)/19601
 if kind=='silver':return (u+alpha*v)/(1+alpha)
 if kind.startswith('pow'):return (8*u+v**int(kind[3:]))/9
 raise ValueError(kind)
def axes(kind,u,v):
 if kind in ('mesh_mix','patch_mix'):
  s=min(u,v)if kind=='mesh_mix'else u*v
  a=(u-s)*F(24,25)+s*F(12,13)
  b=(u-s)*F(7,25)+s*F(5,13)
  return [(a,-b),(b,a)]
 t=field(kind,u,v)
 return [(t,0),(0,t)]
def reply(kind,n,i,j,x,y):
 a,b=(round(c*x+d*y) for c,d in axes(kind,F(i,n),F(j,n)))
 return [a,0,b]
def verdict(low,high,mode,g,lo_ok=True,hi_ok=True):
 # low/high are extrema of E squared on the closure of the feasible set.
 g=F(g);s=(5-g)**2;t=(5+g)**2
 left=low<s or low==s and lo_ok
 right=high>t or high==t and hi_ok
 if mode=='promise':
  return 'ambiguous' if left and right else 'pass' if left else 'fail' if right else 'promise-conflict'
 assert mode=='review'
 if high<=25:return 'pass'
 if low>25 or low==25 and not lo_ok:return 'fail'
 return 'need-more' if left or right else 'review'
def receive(kind,p,records,mode,g):
 n=1<<p
 basic=kind not in ('mesh_mix','patch_mix')
 # Canonical scalar bands for the two rows of a single normalized matrix.
 caps=[[None,None],[None,None]]
 seen={}
 for i,j,r in records:
  assert 0<i<n and 0<j<n and len(r)==3 and all(type(z)==int for z in r)
  if r[1] or (i,j)in seen and seen[i,j]!=r:return dict(label='conflict')
  seen[i,j]=r
  if not basic:assert (j>=i if kind=='mesh_mix' else 2*j==n)
  a=field(kind,F(i,n),F(j,n))if basic else F(i,n)
  assert a>0
  for h,z in enumerate([r[0],r[2]]):
   for k in (0,1):
    t=F(2*z+2*k-1,2)/a
    if caps[h][k] is None or (t<caps[h][k][0] if k else t>caps[h][k][0]):caps[h][k]=(t,z%2==0)
    elif caps[h][k][0]==t and z%2:caps[h][k]=(t,False)
 if basic:
  L=[];H=[];le=he=True
  for l,r in caps:
   x,lc=(3,True)if not l or l[0]<3 else l
   y,hc=(4,True)if not r or r[0]>4 else r
   if y<x or y==x and not(lc and hc):return dict(label='conflict')
   L.append(x);H.append(y);le &= lc;he &= hc
  lo=sum(x*x for x in L);hi=sum(y*y for y in H)
 else:
  # Linear strips plus the true [3,4]^2 prior. An exact polygon with open facets.
  I=[(1,0,4,True),(-1,0,-3,True),(0,1,4,True),(0,-1,-3,True)]
  Z=axes(kind,F(1),F(1)if kind=='mesh_mix'else F(1,2))
  for (a,b),(l,r) in zip(Z,caps):
   if r:I.append((a,b,*r))
   if l:I.append((-a,-b,-l[0],l[1]))
  fits=lambda x,y:all(a*x+b*y<=c for a,b,c,h in I)
  ok=lambda x,y:all(a*x+b*y<c or h and a*x+b*y==c for a,b,c,h in I)
  verts=[]
  for (a,b,c,_),(d,e,f,_)in combinations(I,2):
   t=a*e-b*d
   if t:
    x,y=F(c*e-f*b,t),F(a*f-c*d,t)
    if fits(x,y):verts.append((x,y))
  if not verts or not ok(*(sum(col)/len(verts)for col in zip(*verts))):return dict(label='conflict')
  can=verts[:]
  for a,b,c,h in I:
   f=F(c,a*a+b*b)
   if fits(f*a,f*b):can.append((f*a,f*b))
  dist=lambda z:z[0]**2+z[1]**2
  lo=min(map(dist,can));hi=max(map(dist,can))
  le,he=[any(dist(z)==q and ok(*z)for z in can)for q in (lo,hi)]
 return dict(label=verdict(lo,hi,mode,g,le,he),E2=[str(lo),str(hi)],attained=[le,he])
if __name__=='__main__':
 import sys
 for x in json.loads(Path(sys.argv[1]).read_text(encoding='utf8')):
  z=receive(x['kind'],x['p'],x['records'],x['mode'],F(x['gamma']))
  print(x['kind'],x['p'],len(x['records']),z['label'])
