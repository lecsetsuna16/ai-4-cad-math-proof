"""Additional analytical control, outside the frozen selection experiment.
No source calls. Uses the public original shell with anti-linked weights.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
if not __debug__:raise RuntimeError('assertions required')
D=Path(__file__).resolve().parent
C=[F(1,2),F(3,8)]
one=F(1);half=F(1,2);R=F(1,4);rho=F(1,100000);protect=1001*rho
def status(x,y,c):
 a,b=abs(x-c),abs(y-half)
 low=max(0,a-protect)**2+max(0,b-protect)**2
 high=(a+protect)**2+(b+protect)**2
 return 1 if low>R**2 else 0 if high<R**2 else None
def hull(x,y,i):
 u=x-i
 return (min(u,1-u,y,1-y)>protect and (x-protect>F(3,16) or y-protect>F(3,16) or x+protect<F(1,20))
         and (x+protect<F(7,4) or y+protect<F(3,4)))
def coeff(u,v):
 return 4*u*(1-u)*v*(1-v)
def value(K,B,w):return K*B*w/(1+(w-1)*B)
def cap(K,B,t):return t*(1-B)/(B*(K-t))
def grid(b):
 return product((F(j,2**b)for j in range(1,2**b)),repeat=2)
def run():
 # Single positive qualification plus the possibility of an unknown reply does not force identification.
 # Look for a PAIR that works under an extra promise of at least one confirmation.
 qs=[]
 for b in [1,2,3]:
  table={}
  for x,y in grid(b):
   if not hull(x,y,0):continue
   pattern=tuple(status(x,y,c)for c in C)
   if None not in pattern:table.setdefault(pattern,[]).append([x,y])
  if (0,1)in table and (1,0)in table:
   qs=[table[1,0][0],table[0,1][0]]
   break
 assert b==3 and qs
 # Joint rejection solely from coefficients of all safe point boxes.
 # At every legal single point at least one source works even for exact point tests.
 K=[24,20]
 assert value(24,F(15,64),F(4,5))<5 and value(20,R,F(4,5))<5
 dual=[]
 for i in [0,1]:
  vals=[]
  for u,y in grid(3):
   x=u+i
   if not hull(x,y,i)or any(status(x,y,c)!=1 for c in C):continue
   bmin=min(coeff(u+k*rho,y+l*rho) for k,l in product([-1,1],repeat=2))
   vals.append((bmin,x,y))
  v,x,y=max(vals)
  dual.append(dict(xy=[x,y],Bmin=v,upper_if_at_most_5_2=cap(K[i],v,F(26,5))))
 assert sum(d['upper_if_at_most_5_2']for d in dual)<F(12,5)
 # All retained protected b<=2 positions of the centered case simultaneously pass on one legitimate net.
 ok=[F(7,5),F(1)];assert sum(ok)==F(12,5)
 coarse=[[],[]]
 for i in [0,1]:
  for u,y in grid(2):
   x=u+i
   if not hull(x,y,i)or status(x,y,C[0])!=1:continue
   h=value(K[i],coeff(u,y),ok[i])
   assert h<=5
   coarse[i].append([x,y,h])
 assert all(coarse)
 # Common zero qualification history, common exact height on all jointly legal sites for equal weight .95.
 P=[max(value(24,M,F(19,20)),value(20,R,F(19,20))) for M in [F(49,256),F(15,64)]]
 assert P[0]<5<P[1]
 out=dict(label='post-freeze exact control',one_sided_with_positive_promise=qs,
      one_sided_without_promise_peaks=P,anti_sum=F(12,5),joint=dual,coarse_for_center=coarse)
 (D/'Joint31.json').write_text(json.dumps(out,indent=1,default=str),encoding='utf8')
 print('PASS joint no-read proof',dual,'paired positive sites',qs)
if __name__=='__main__':run()
