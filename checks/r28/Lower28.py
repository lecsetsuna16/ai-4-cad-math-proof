"""Continuous-address adversary and physical-grid collisions, checked by rational polynomials."""
from Poly28 import *
G=F(1,10**7)
def combos(e,y,z,w):
 return [(e+y+z+w)/4,(e-y+z-w)/4,(e+y-z-w)/4,(e-y-z+w)/4]
def gates(delta):
 # On the subfamily with w = 2y/3 + e, z=0, write f = base + u (a e - c y).
 d=add(pc(3),u)
 h=add(mul(d,v),sc(u,-4),sc(mul(mul(d,sub(pc(1),u)),mul(v,sub(pc(1),v))),delta))
 a=add(d,h);c=sub(sc(mul(d,sub(pc(1),u)),2),sc(h,F(2,3)))
 assert min(bern(a,deg(a,0),deg(a,1)))>=0
 line=F(452,100);t=(line-2)/3
 P=sub(sc(c,F(51,10)),a)
 mins=[]
 for l,r,H in [(0,t,pc(1)),(t,F(1),sub(pc(line/2),sc(u,F(3,2))))]:
  f=subxy(subxy(P,u,mul(v,H)),add(pc(l),sc(u,r-l)),v)
  Z=bern(f,deg(f,0),deg(f,1));mins.append(min(Z))
  assert min(Z)>0
 return mins
def check():
 # Box slack even after the common perturbation in the three-rank construction.
 g=G;Y=F(599,100000)
 assert F(599,100000)+F(51,20)*2*g<F(5999,10**6)
 assert F(5,3)*F(5999,10**6)+2*g<F(1,100)
 assert 3*g+F(3)*F(6,1000)<F(2,100)
 # Strict and promise respectively. Keep variable x,z weights in the task.
 out={}
 for key,step,ranks in [('strict',F(512,100),3),('promise',F(1024,100),2)]:
  assert step>F(51,10)*(F(1001,1000)if ranks==3 else 2)
  n=int(2*Y/(step*g));q=(n*ranks-1).bit_length()
  out[key]=dict(n=n,leaves=n*ranks,lower=q)
 assert out['strict']['lower']==17 and out['promise']['lower']==15
 assert F(1,1<<18)>33*g
 # An all-menu pair for both C cases.
 x=combos(-g,10*g,F(0),F(20,3)*g-g);y=combos(g,10*g,F(0),F(20,3)*g+g)
 assert max(map(abs,x+y))<F(1,400) and sum(x)==-g and sum(y)==g
 out['pair']=[x,y]
 out['bernstein']=[gates(delta)for delta in (F(1,8),F(0))]
 # Legacy B lower bound, same interface and task band.
 n=int(F(1998,100000)/(F(456,100)*g))
 assert n==43815 and 3*n>2**17
 assert (F(101,20)-F(1,2))*F(1001,1000)<F(456,100)
 assert 5*F(91,101)-F(20,10100)-g>F(9,2)
 assert 2*G*F(111,40)<F(1,100000)
 dump('Lower-28.json',out)
 print('PASS lower bounds',out)
if __name__=='__main__':check()
