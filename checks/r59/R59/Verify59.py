from fractions import Fraction as Q
from pathlib import Path
from math import comb
import json
assert __debug__
def at(A,t):
    while len(A)>1:A=[u+(v-u)*t for u,v in zip(A,A[1:])]
    return A[0]
def read(H,u,v):return at([at(list(map(Q,r)),v) for r in H],u)
Z=json.loads(Path(__file__).with_name('heights.json').read_bytes())
u,v=map(Q,Z['witness']);A=Z['plus'];B=Z['minus']
assert len(A)==len(B)==8 and all(len(t)==6 for t in A+B)
assert all(Q(a)==-Q(b) for r,s in zip(A,B) for a,b in zip(r,s))
assert [(i,j) for i,r in enumerate(A) for j,x in enumerate(r) if Q(x)]==[(3,2)]
assert u*7==3 and v*5==2
assert read(A,u,v)==6 and read(B,u,v)==-6
p,q=Z['grid'];assert p==5 and q==4
assert Z['panels']==[[i,j] for i in range(p) for j in range(q) if (i,j) not in [(1,1),(3,2)]]
assert [int(p*u),int(q*v)] in Z['panels']
x,y=Z['subdivisions']
loss=sum(Q(12*sum(j*j for j in range(1,n+1)),k) for n,k in [(7,x),(5,y)])
assert 6-loss>Q(11,2)
print('registered peak',read(A,u,v),'control height',A[3][2],'um')
print('finite query family',len(Z['panels'])*(x+1)*(y+1),'before duplicate removal, loss',loss,float(loss))
def clog(n,d=1):
    j=n.bit_length()-d.bit_length()
    if j<0:return 0
    return j+int(d*2**j<n)
for ratio in (6,12,24,60,120):
    n=48
    print(ratio,'ball',clog(ratio**n),clog((1+2*ratio)**n),'sphere',
          clog((ratio+1)**n-(ratio-1)**n,2**n),clog((2*ratio+1)**n-(2*ratio-1)**n))
# Arithmetic tests of a nontrivial exact canonical form obstruction for unordered data.
# Two arbitrary distinct positions |p|=1 and its opposite yield invariant quadratic code.
for j in range(101):
    t=Q(j,100);x=(1-t*t)/(1+t*t);y=2*t/(1+t*t)
    assert x*x+y*y==1
    enc=lambda x,y:(x*x-y*y,2*x*y)
    assert enc(x,y)==enc(-x,-y)
print('PASS 59')
