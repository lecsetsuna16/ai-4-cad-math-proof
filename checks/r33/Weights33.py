"""Fixed Euclidean poles. A common, explicitly specified rejected anchor.
No application file is needed."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
O=F(1);Z=F(0);H=O/2;W=F(19,20)
def site(u):
 v=1-u
 return [v**3,3*u*v*v,3*u*u*v,u**3]
def nominal(u):return sum(a*b for a,b in zip(site(u),[0,1,429,430]))
def prefix(w,p):
 assert F(15,16)<=w<=1 and round(8*w)==8
 return min(2**p-1,int(2**p*(16*w-15)))
def valid(a,b):
 assert all(F(15,16)<=w<=1 and round(8*w)==8 for w in [a,b])
 assert 1-min(a,b)>F(1,2**30)
def dx(u,w,z):
 i,j=site(u)[:2]
 A=(1-w)*i;B=(1-z)*j
 return ((A+B)*nominal(u)-B)/(1-A-B)
def full(a,b,N=256):
 valid(a,b)
 # y ranges over [0,1]. X0 is increasing, each cubic factor is bounded separately.
 rows=[]
 for i in range(N):
  l=F(i,N);h=F(i+1,N)
  p=min(site(l)[1],site(h)[1])*(1-b)
  q=site(min(h,max(l,F(1,3))))[1]*(1-b)
  m=(1-a)*site(l)[0]+q
  x=max(q,m*nominal(h)-p)
  upper2=(x*x+41*m*m)/(1-m)**2
  assert upper2<25,(a,b,i,float(upper2))
  rows.append(upper2)
 return max(rows)
def run():
 true=[W,W];valid(*true);left=F(31,32)-F(1,4096);near=F(61,64)-F(1,4096)
 r=[(i,j,a,b,full(a,b)) for i,j,a,b in [(0,3,O,W),(3,0,W,O),(1,2,left,near),(2,1,near,left)]]
 for i,j,a,b,z in r:
  assert prefix(W,i)==prefix(a,i) and prefix(W,j)==prefix(b,j)
 assert {tuple((i,j))for i,j,*_ in r}=={(i,3-i)for i in range(4)}
 assert prefix(W,2)==0
 lower=dx(H,F(61,64),F(61,64))
 assert dx(H,W,W)>lower>5
 # D=0 allows a genuine change of projection derivative at the same address.
 u=next(F(i,10000)for i in range(1,5000)if
  (nominal(F(i,10000))+dx(F(i,10000),F(15,16),W)>1>nominal(F(i,10000))+dx(F(i,10000),1,W)))
 # separate example: quadratic Bernstein section in X,Z, variable outer weights max=1, middle weight 1/2
 for w,k in [(H,F(1,5)),(F(6,7),F(1,20))]:
  assert (1-w)/(2+w)==k and round(10/(2+w))==4
 assert (2+F(6,7))*F(7,2)==10 and round(F(7,2))==4
 print('PASS weight route',float(dx(H,W,W)),float(lower),u,[(i,j,float(v)**.5)for i,j,a,b,v in r])
 return dict(control_x=[0,1,429,430],control_z=[0,2,-2,0],control_y=[0,20],reference='all weights one',
  common=true,threshold_um=5,center_x_error=dx(H,W,W),forced_by_two_each=lower,pass_rows=r,sign_flip_x=u,
  disconnected=dict(code=4,ranges=[['-1/5','-1/20'],['1/20','1/5']]))
if __name__=='__main__':
 Path('Weights33.json').write_text(json.dumps(run(),default=str,indent=1),encoding='utf8')
