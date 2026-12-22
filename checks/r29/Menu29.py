"""New continuous one-parameter family. Strict optimal cost 1 versus impossibility
when inverse chart coordinates are rounded before composition.
"""
from fractions import Fraction as F
from itertools import product
import json
G=F(1,10**7);Q=2**34;N=2**18
def loc(x):return F(round(x*Q),Q)
def phi(x):return x/(2-x)
def psi(x):return 2*x/(1+x)
def g(u):return 5*u+F(176,63)*u*(1-u)
def h(u):return u*(1001*((16*u-9)/7)**2-1)/1000
def f(u,e):return g(u)+e*h(u)
def half(n):return min((abs(491*i*n-176*i*i-63*j*n*n//2),i,j)for i in range(1,n)if 16*i!=9*n for j in range(1,10,2))
u=F(9,16);v=loc(phi(loc(psi(u))))
assert psi(u)==F(18,25)and v==u-F(1,Q)
assert h(u)==-F(9,16000)and g(u)==F(7,2)and f(F(1),2*G)==5+2*G
assert F(1001,1000)*F(81,49)+F(1,1000)<2
assert 2+F(1001,1000)*F(2*9*16,49)<8 and 5-F(176,63)>8*2*G
assert g(v)+2*G*abs(h(v))<F(7,2)
assert g(v)-2*G*abs(h(v))>F(5,2)
gap,nearest,j=half(N);delta=F(gap,63*N*N)
assert delta>4*G+F(12,Q)
def labels(p):return [round(f(p,k*G))for k in (-2,-1,0,1,2)]
assert labels(u)==[4,4,4,3,3] and labels(v)==[3]*5
# Redundant physical-grid test for both extrema and every interior u, valid also for subgrids.
def ir(a,b):
 i,j=divmod(a,b);return i+int(2*j>b or 2*j==b and i%2)
def endpoints(i):
 # h = i*[1001*(16i-9Q)^2-49Q^2]/(49000 Q^3)
 p=491*i*Q-176*i*i;s=i*(1001*(16*i-9*Q)**2-49*Q*Q)
 t=49000*Q*10**7
 return [ir(p*t+k*63*s,63*Q*Q*t)for k in (-2,2)]
a=[];b=[];maxdev=0;fixed=0
for i in range(1,N):
 x=i*(Q//N);z=ir(2*x*Q,x+Q);r=ir(z*Q,2*Q-z)
 z2=ir(4*x*Q,x+Q)
 assert ir(z2*Q,4*Q-z2)==x
 fixed+=1
 maxdev=max(maxdev,abs(r-x))
 if endpoints(x)[0]!=endpoints(x)[1]:a.append(i)
 if endpoints(r)[0]!=endpoints(r)[1]:b.append(i)
assert a==[9*N//16]and b==[]and maxdev<=1
out=dict(G=G,Q=Q,p=18,index=a,u=u,u_early=v,exact=labels(u),early=labels(v),
         restored_one_extra_bit=fixed,max_physical_ticks=maxdev,min_off_target_gap=delta,i=nearest,nearest_half=j,
         extra_precision_test=loc(phi(loc(psi(F(1,2)))))==F(1,2))
assert out['extra_precision_test']
print(json.dumps(out,default=str))
