"""Synthetic inner-ring example. Deliberately NOT billed as a BCC panel job."""
from fractions import Fraction as F
from math import isqrt
from itertools import product
def ceilroot(z):
 k=isqrt(z.numerator//z.denominator)
 return k+(k*k!=z)
def main():
 # s=(2u-1)^2+(2v-1)^2. On the four squares s has degree-(2,2)
 # coefficients in [0,2]. Degree elevation is by convex combination.
 for i,j in product([0,1],repeat=2):
  x=[1-i,0,i];y=[1-j,0,j]
  for a,b in product(x,y):
   assert F(63,64)<1-F(1,250)*(a+b)<=1
 # All dimensions nm for displacement, registered UV on the 16-bit grid.
 u,v=F(49152,65536),F(57344,65536);s=(2*u-1)**2+(2*v-1)**2
 assert s==F(13,16)
 Y=[1800,2300,1300]
 def norm2(z):return sum(t*t for t in z)
 # Response ratio to the largest retained value decreases as alpha increases.
 def scale(a,x):return (1-x/2)/(1-a*x)
 lo,hi=F(1,400),F(1,250)
 upper=norm2([abs(y)+F(1,2)for y in Y])*(scale(lo,F(1,4))/scale(lo,s))**2
 assert upper<5000**2
 for a in [lo,hi]:
  e=[y/scale(a,s)for y in Y]
  assert max(map(abs,e))<6000
  assert norm2(e)>5000**2
  assert [round(z*scale(a,s)) for z in e]==Y
 assert 6000*scale(lo,F(1,4))>5000
 print('PASS inner ring: one mandatory report, retained upper nm <=',ceilroot(upper))
if __name__=='__main__':main()
