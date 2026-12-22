"""Arithmetic for the lower bounds and small-distortion construction.
The existential high-depth chart is NOT built or timed by this check."""
from fractions import Fraction as F
from itertools import product
from math import ceil
G=F(1,10**7)
def leaves():
 # The three ordered subfamilies, with room for both a generic shift
 # avoiding finitely many cuts and one interpolated opposite candidate.
 alpha=F(101,20)
 assert (alpha-F(1,2))*F(1001,1000)<F(456,100)
 assert 2*G*(alpha+F(1,2))/2<100*G
 assert 5*F(91,101)-F(20,10100)-G>F(9,2)
 assert 2*(2*F(1,100)+G)<1
 n=int(2*(F(1,100)-100*G)/(F(456,100)*G))
 assert 2**17<3*n<=2**18 and (2**7-1)**2<n-1
 m=int(2*(F(1,100)-100*G)/(F(912,100)*G))
 assert 2**15<2*m<=2**16
 print('B ordered count',n,3*n,'promise',m,2*m)
 # A, mixed endpoints squeezed by monotonicity; margin on one side only.
 assert F(12,13)*F(4,5)-F(5,13)==F(23,65)
 assert F(23,65)*F(5,2)>F(10,13)
 n=int(F(2,5)/(5*G))+1
 assert (2**9-1)**2*2<n-1 and 3**12<n
 print('A ordered count',n)
def algebra():
 # Entire grid, before and after the piecewise vertical rescaling.
 assert 38*G<F(1,2**18)
 assert F(11,6)<F(38,20)
 # If 2-u-v is tiny then both signs stay above 4.5.
 assert 5*(1-F(1,1000))-42*G>F(9,2)
 assert 4*G*1000+20*G<F(1,100)
 # A: minimum response derivative and Gram bounds.
 assert (1-F(325+11700,325**2))*F(11,10)**2>1
 assert (F(228,325)>0 and F(1788,325)>0)
def det(a,b,c):
 return sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-c[(i+1)%3]*b[(i+2)%3])for i in range(3))
def bands():
 R=[];e=F(1,1024)
 W=[(31,36,1,3),(63,71,1,5),(29,39,3,5)]
 for i,j,v,z in W:
  a,b,h,t=F(i,100),F(j,100),F(v,4),F(z,2)
  def row(u,s):return (u,u*(u+s),s)
  def y(u,s,k):return (3+k*F(1,10))*u+s*(2+k*F(1,10))+k*F(1,100)*u*(u+s)
  assert h-e>b/4 and F(1,4)<a<b<F(3,4)
  assert y(a,h+e,1)<t-F(1,200)and y(b,h-e,-1)>t+F(1,200)
  options=[]
  for s in [h-e,h+e]:
   options.extend([row(a,s),row(b,s),((a+b)/2,a*b+s*(a+b)/2,s)])
  R.append(options)
 m=F(100);L=K=F(0)
 for r in product(*R):
  z=det(*r);m=min(z,m);assert z>0
  for b in [(1,0,0),(0,1,0),(0,0,1),(1,2,1)]:
   t=sum(abs(det(*[b if k==i else c for k,c in enumerate(r)])) for i in range(3))/z
   if b==(1,2,1):K=max(K,t)
   else:L=max(L,t)
 assert m>F(41,1000) and K<20 and L<16
 print('216 products: det, task norm, raw norm',float(m),float(K),float(L))
 # For every p>=20 use centered row shifts on a 1/N^2 physical grid.
 p=26;N=1<<p;delta=F(32768*p,N*N)
 assert F(2*8192*20,2**20)<1 and 8192*F(313,100)+4<=32768
 assert 3*(2*N*N)**3<2**(16*p)
 assert 256*delta<G and 256*4*delta>=G
 print('small-distortion theoretical example p=26, task diameter',float(256*delta))
if __name__=='__main__':
 leaves();algebra();bands()
