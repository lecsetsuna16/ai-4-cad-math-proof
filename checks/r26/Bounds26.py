"""Small exact domain checks for the symbolic arguments in Research-26."""
from Maps26 import *
from Design26 import selector,mesh
def checks():
 q=Q(2,25);a=Q(7,2)
 # 2.99 < sqrt(t) < 4.01; derivative of the Pade correction.
 corr=2*q**12
 shift=24*q**11*a/(Q(299,100)*(a+Q(299,100))**2)
 assert shift<Q(1,10**11)
 assert Q(5,4)/Q(401,100)**3*(1-corr)-shift>Q(19,1000)
 assert Q(5,4)/Q(299,100)**3+shift<Q(5,100)
 assert (1+Q(4,8990))**12 < Q(10054,10000)
 for m in ['promise','review']:
  T,A=selector(m)
  assert A['min_p']==T.p and A['lower_queries']==A['worst_points']
  assert (1<<(A['lower_queries']-1))<A['lower_leaves']<=1<<A['lower_queries']
  assert T.C*T.h+4*T.s<Q(4,1000)
  assert T.h*T.N+4*T.s*T.N/4<Q(4,1000)
  assert Q(7)<T.M*T.h*16/15<8
  assert T.M*T.h*16/15*Q(19,1000)>Q(14,100)
  assert Q(5,2)/Q(299,100)*32<27
  assert Q(25,10**9)>A['per_cut_error']
  # size of one norming line per reply and available front slots
  R=T.n;n=T.n.bit_length();prefix=[]
  for i in range(n-1,-1,-1):
   k=min(R,2**i);assert 1<=k<=1<<i
   R-=k;prefix.append(k)
   if not R:break
  assert not R
  print(m,'admissible ordered blocks',prefix)
 # Strict task radius versus shadow from the original chart, with real 32-bit rounding
 w=Q(32,9*16384**2)+Q(1,2**32)
 wide=Q(8)*Q(32,5)*w*2
 assert wide<Q(1,100)
 # Near the target, the sum of both cube maxima is <= (37*25.01 - 288)/7
 cube=(37*Q(2501,100)-288)/7
 assert Q(4,5)*w*cube<10*G-G**2
 print('old chart 32-bit locator critical squared error',float(Q(4,5)*w*cube))
 H=mesh();assert H['points']==25
 for m in [Mesh(),Scalar('review'),Scalar('promise')]:
  for i in (0,1,55,126,127,130,499,510,511,512):
   for j in (0,1,16,128,256,257,264,499,512):
    a,b=Q(i,512),Q(j,512)
    u,v=m.transform(a,b)
    assert 0<=u<=1 and 0<=v<=1
    l,r,y=inverse_box(m,u,v,11)
    assert l<=a<=r and y==b
 print('PASS exact ratios, folded rows, inverse consistency checks')
if __name__=='__main__':checks()
