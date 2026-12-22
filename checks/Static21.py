"""Full original position cells only. Additional static check for R20 coefficients.
Never depends on observations, identity or grading. No extra coordinate / weight bits."""
from itertools import permutations,product
from functools import cmp_to_key
from fractions import Fraction as Q
from math import lcm
from Receiver20 import Receiver
from Joint20 import Joint
from Gate20 import Z
k=(Q(189,500),Q(189,500),Q(1500,3969))
K=tuple(tuple(v*s*t for v,s,t in zip(m,k,sign)) for m in permutations((2,1,0))
   for sign in product((1,-1),repeat=3) if all(x or y==1 for x,y in zip(m,sign)))
assert len(K)==24
def axis(terms,j,ed,ec):
 # A signed ratio bound incl. a symmetric group slack. For nonnegative
 # numerator the smallest denominator is adverse, for negative the largest.
 def compare(a,b):
  return b[j]*a[0]-a[j]*b[0]
 T=sorted(terms,key=cmp_to_key(compare))
 d=sum(a[0]*a[4]for a in T);n=sum(a[j]*a[4]for a in T)+ec
 assert d>ed
 # Max ratio with an additive denominator constant has a prefix maximizer.
 def maxratio(d,n):
  b=n;a=d
  for v in T:
   s=v[5]-v[4];d+=v[0]*s;n+=v[j]*s
   if n*a>b*d:a=d;b=n
  return Q(b,a)
 return max(maxratio(d-ed,n),maxratio(d+ed,n))
def chord(g,f):
 # e_i bounded separately for D=1. No membership claim for this relaxation.
 D={};es=[0]*4
 for i,row in f.items():
  a=g.group[i];r=D.setdefault(a,[0,0,0,0,g.L[a],g.H[a]])
  for j,x in enumerate(row):r[j]+=x;es[j]+=g.e[i]*abs(x)
 T=list(D.values())
 U=[axis(T,j,es[0],es[j])for j in (1,2,3)]
 for row in T:row[1:4]=[-x for x in row[1:4]]
 L=[-axis(T,j,es[0],es[j])for j in (1,2,3)]
 for row in T:row[1:4]=[-x for x in row[1:4]]
 # Secants on each coordinate. Check their SUM by a shared weight support.
 for p in K:
  if sum(max(abs(x+a),abs(x+b))**2 for x,a,b in zip(p,L,U))<=1:continue
  b=1+sum(a*c-x*x for x,a,c in zip(p,L,U))
  r=[-b]+[2*x+a+c for x,a,c in zip(p,L,U)]
  scale=lcm(*(x.denominator for x in r))
  z=[int(x*scale) for x in r]
  total=sum(abs(t)*e for t,e in zip(z,es))
  for a in T:
   tmp=sum(x*y for x,y in zip(a,z))
   total+=tmp*(a[5]if tmp>0 else a[4])
  if total>0:return False
 return True
class Tight(Joint):
 def comp(self,f):
  if super().comp(f):return True
  self.called+=1
  if chord(self,f):self.improved+=1;return True
  return False
 def prove(self,*a,**kw):
  self.called=self.improved=0
  c=super().prove(*a,**kw)
  c.update(chord=self.called,more=self.improved)
  return c
def stat(j,g):
 r=Receiver(j,g)
 e=Tight(j,r.engine.g)
 a=e.prove(96)
 return {**a,'keep':r.keep}
