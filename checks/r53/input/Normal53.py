"""Rational arithmetic on a regular polynomial (4,1) Bezier patch; no STEP input."""
from fractions import Fraction as F
from math import comb
from itertools import product
if not __debug__:raise ValueError('No -O')
a=F(11,10)
def bc(power,i,n):
    # Bernstein coefficient i of [a(2u-1)]^power, at degree n
    return a**power*sum(F(comb(power,k)*(-1)**(power-k)*2**k*comb(i,k),comb(n,k))
                        for k in range(min(i,power)+1))
def point(i,j):
    c=lambda k:bc(k,i,4)
    return ((1+j)*(1-6*c(2)+c(4)),(1+j)*(4*c(1)-4*c(3)),c(3)*(j-F(1,2))/16)
P={(i,j):point(i,j) for i,j in product(range(5),range(2))}
def diff(x,y,d):
    return tuple(d*(a-b) for a,b in zip(x,y))
def cross(x,y):
    return tuple(x[i-2]*y[i-1]-x[i-1]*y[i-2] for i in range(3))
def bern(n,i,x):
    return comb(n,i)*x**i*(1-x)**(n-i)
def value(S,m,n,u,v):
    return tuple(sum(h[k]*bern(m,i,u)*bern(n,j,v) for (i,j),h in S.items()) for k in range(3))
U={(i,j):diff(P[i+1,j],P[i,j],4) for i,j in product(range(4),range(2))}
V={(i,0):diff(P[i,1],P[i,0],1) for i in range(5)}
def normal(u,v):
    return cross(value(U,3,1,u,v),value(V,4,0,u,v))
v=F(1,2); e=normal(v,v)
assert e[0]==e[1]==0 and e[2]<0
# Product of degrees (3,1) and (4,0), projected onto the center unit normal.
f=[]
for i,j in product(range(8),range(2)):
    coeff=sum(-cross(U[k,j],V[i-k,0])[2]*F(comb(3,k)*comb(4,i-k),comb(7,i))
              for k in range(4) if 0<=i-k<=4)
    ref=8*a*(1+j)*sum(comb(3,r)*bc(2*r,i,7) for r in range(4))
    assert coeff==ref and coeff>0
    f.append(coeff)
u,t=F(1,22),F(21,22)
p=value(P,4,1,u,v);q=value(P,4,1,t,v)
assert p==q==(-6,0,0)
assert any(cross(normal(u,v),normal(t,v)))
print('center cross',*e)
print('number of positive coefficients',len(f),'minimum',min(f))
print('common point',*p,'normals',*normal(u,v),'and',*normal(t,v))
# XY double images arise only when t2=-1/t1, r2=r1*t1^4.
# For s=abs(t1)>=1 and r=1+v, equal z requires:
# r2=3/2*(s^4-s^2+1), r1=3/2*(1-s^-2+s^-4).
assert F(3,2)*(a**4-a*a+1)<2
assert F(3,2)*F(3,4)>1
print('at most one preimage on the spatial boundary for each double image')
print('PASS')
