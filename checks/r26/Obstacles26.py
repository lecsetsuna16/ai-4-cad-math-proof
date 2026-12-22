"""Exact negative and threshold checks. No imports from the selectors."""
from fractions import Fraction as F
from math import isqrt,ceil
from pathlib import Path
import json
if not __debug__:raise RuntimeError("assertions must be enabled")
G=F(1,10**7)
def check25():
 d=10**12;D=F(1,d)
 x=(3476401420024,3593693387983);y=(3476401636121,3593693619065)
 A,B=[sum(t*t for t in z)for z in (x,y)]
 assert 3*d<min(x)<max(y)<4*d and all(i<j for i,j in zip(x,y))
 assert A<(5*d-10**5)**2 and B>(5*d+10**5)**2
 # Intersect the exact real threshold interval separately with the three
 # affine parts of each row. No row search and no floating-point rounding.
 n=8192
 total=0
 for j in range(1,n):
  pieces=[(8*n*n+2*j*j,0,1,n//2),(8*n*n,n*j*j,n//2+1,15*n//16),
          (24*n*n-16*j*j,16*n*j*j-15*n**3,15*n//16+1,n-1)]
  for slope,z,l,h in pieces:
   assert slope>0
   for a,b in zip(x,y):
    for o in (1,3,5,7):
     C=9*n**3*d*o
     i=max(l,-((2*b*z-C)//(2*b*slope)))
     k=min(h,(C-2*a*z)//(2*a*slope))
     assert i>k
   total+=h-l+1
 assert total==8191**2
 def rr(i,j,n,pair):
  u,v=F(i,n),F(j,n)
  if u<=F(1,2):f=u*(8+2*v*v)/9
  elif 16*u<=15:f=(8*u+v*v)/9
  else:f=1-(1-u)*(24-16*v*v)/9
  return [round(p*f*D)for p in pair]
 old=((3476321511798,3593770685034),(3476321767708,3593770718529))
 for i in (1123,3369):assert rr(i,6958,n,old[0])!=rr(i,6958,n,old[1])
 sep=[rr(13255,106,n*2,p)for p in (x,y)]
 assert sep==[[2,3],[3,3]]
 n=2**14;assert {j*j%(8*n)for j in range(1,n)}>=set(range(4,n*8,32))
 w=F(32,9*n*n)
 bound=w*(37*F(5001,1000)**2-288)/7/(F(4999,1000)*F(5,2))
 assert bound<G
 return dict(full_grid=total,lower13=[x,y],D=d,upper14=bound,separator14=sep)
def physical(review):
 p=25 if review else 24;N=1<<p
 a=16-F(105 if review else 210,10**8);b=16-F(2 if review else 4,10**8)
 t=(25 if review else (5-G)**2)-a
 assert 9<a<b<16 and 9<t<16 and b+t>(5+G)**2
 for o in (1,3,5,7):
  # even inclusive physical grid, ties conservatively counted as conflicts
  S=(o*N//2)**2
  i=isqrt(int(S/b))
  if i*i*b<S:i+=1
  assert (i-1)**2*b<S<=i*i*b and (i>N or i*i*a>S)
 N*=2
 I=F(5,2)*N/F(3505,1000)
 pivot=F(5,2)*N/int(I)
 assert F(3505,1000)<=pivot<F(351,100)
 # derivative of squared magnitude in a half-code bin
 c=4*4**3/7
 assert 4*F(351,100)**3/5<c
 assert 2*F(351,100)**2<25 and 25+2*c/N<F(2501,100)
 assert F(33,10)**2+F(377,100)**2>F(2501,100)
 d=max(4*F(33,10)**3/5+F(256,7),4*F(351,100)**3/5+4*F(377,100)**3/7)
 assert 4*F(377,100)**3/7<4*F(351,100)**3/5
 assert d/N<(10*G-G**2 if review else 20*G)
 return dict(failed_depth=p,square_pair=[a,b],common_Y2=t,exact_internal_min=p+1,pivot=pivot,critical=d/N)
def mesh():
 N=4096
 x=3+F(56,10**8);y=4-F(56,10**8);z=4-F(26,10**8)
 assert x*x+y*y<(5-G)**2 and x*x+z*z>(5+G)**2
 def rot(a,b):return [(24*a-7*b)/25,(7*a+24*b)/25],[(12*a-5*b)/13,(5*a+12*b)/13]
 c0,c1=rot(F(3),F(4))
 assert all(u.denominator==1 for u in [t*325 for t in c0+c1])
 assert all(((s-t)*325/2).denominator==1 for s,t in zip(c0,c1))
 margins=[]
 for m in [y,z]:
  for vv,cc in zip(rot(x,m),(c0,c1)):
   dx,dz=[v-c for v,c in zip(vv,cc)]
   assert 0<dx<F(1,325*N) and 0<-dz<F(1,325*N)
   margins.append([dx,dz])
 # Same proof for all i/N and j/(2N) in the physical square.
 return dict(both_profiles=True,p=12,x=x,good_y=y,bad_y=z,steps=margins)
def baseline():
 n=1<<16
 x=F(33,10);t=x+4*G;y=F(18781639305449,5*10**12)
 assert x*x+y*y<(5-G)**2 and t*t+y*y>(5+G)**2
 assert all(round(i*x/n)==round(i*t/n)for i in range(n+1))
 return dict(p=16,good_x=x,bad_x=t,y=y)
def misuse():
 # Even if a promise-only strategy is run on grey sources, it has no licence
 # to reject E=5. Instead of relying on a specific comparison path, here is
 # a certificate for a pair of squared-coordinate bins that straddle the line.
 m=3928320;h=(7+G*G)/(m-F(1,2))
 assert 18+(m-1)*h<25<18+m*h
 assert 18+(m-2)*h<(5-G)**2
 return dict(promise_step=h,cell_sum_min=18+(m-2)*h,cell_sum_max=18+m*h)
def run():
 d=dict(chart25=check25(),review=physical(True),promise=physical(False),mesh=mesh(),old=baseline(),grey=misuse())
 Path(__file__).with_name('Obstacles-26.json').write_text(json.dumps(d,default=str,indent=1)+'\n',encoding='utf8')
 print('PASS p13 full proof and old non-transfer, physical minima 26,25, mesh two profiles and scalar identity')
if __name__=='__main__':run()
