"""Exact synthetic tests. No imports from theory code. Python 3.11+, assertions enabled.
python -B R29_menu_check.py
All arithmetic here is exact. Physical UV locations are rounded ONCE after chart evaluation.
"""
from fractions import Fraction as F
from itertools import product
if not __debug__: raise RuntimeError("run without -O")
G=F(1,10**7)
Q=2**34
def phi(x): return x/(2-x)
def inverse(u): return 2*u/(1+u)
def loc(u):return F(round(u*Q),Q)
def f(u,e):return (17*u+3*u*u)/4+u*e
def answers(u):return tuple(round(f(loc(u),e)) for e in (-G,G))
def grid(p):
    # f0(i/n)=(17*i*n+3*i*i)/(4*n*n). Half-integer thresholds j/2, j odd.
    n=2**p
    assert Q%n==0
    diff,i,j=min((abs(17*i*n+3*i*i-2*j*n*n),i,j) for i in range(1,n) for j in range(1,10,2))
    margin=F(diff,4*n*n)
    assert margin>G
    # Address transport: t=2*i/(n+i). phi(t)=i/n by cancellation.
    assert all(2*i*n==i*(2*(n+i)-2*i) for i in range(1,n))
    print('identity bits',p,'all first-coordinate indices',n-1,'nearest half bin',j,'/2','at',i,'distance',margin,float(margin),'same answers everywhere')
    return margin
assert f(F(1),G)==5+G and f(F(1),-G)==5-G
for p in (15,18):grid(p)
s=v=F(1,2)
assert phi(s)==F(1,3) and f(phi(s),0)==F(3,2)
assert v>=loc(phi(s))/4 and answers(phi(s))==(1,2)
print('same index fractions (1/2,1/2):',answers(s),'vs',answers(phi(s)),'at rounded U',loc(phi(s)))
print('warped f:', [float(f(loc(phi(s)),e))for e in (-G,G)])
assert inverse(s)==F(2,3)
assert (inverse(s)*2**15).denominator!=1
assert phi(inverse(s))==s and answers(phi(inverse(s)))==answers(s)
# Counterexample to commuting coordinate rounding and change of variables.
# Old (1/2,1/2) is exactly representable. Its transported t=2/3 is not dyadic.
assert loc(phi(loc(inverse(s))))==s  # inner roundoff is lost for this particular address
u0=F(9,16)
u1=loc(phi(loc(inverse(u0))))
assert inverse(u0)==F(18,25) and u1==u0-F(1,Q)
def extra(u):return 5*u+F(176,63)*u*(1-u)
assert extra(u0)==F(7,2) and (round(extra(u0)),round(extra(u1)))==(4,3)
print('second field, U, exact inverse, prematurely rounded path, answers:',u0,inverse(u0),u1,round(extra(u0)),round(extra(u1)))
# Independent demonstration that support error depends on transporting the joint prior.
# K: diamond |z|+|w|<=1/100. Under (z+w,z-w) its exact image is the square.
r=F(1,100)
K=[(r,0),(-r,0),(0,r),(0,-r)]
S=list(product((-r,r),repeat=2))
assert {(z+w,z-w) for z,w in K}==set(S)
for a,b in product(range(-15,16),repeat=2):
    p,q=F(a+b,2),F(a-b,2)
    assert max(a*z+b*w for z,w in K)==max(p*x+q*y for x,y in S)==r*max(abs(a),abs(b))
assert max(z+w for z,w in S)==2*max(z+w for z,w in K)
print('961 exact support identities. Independent boxes in the old coordinates double the (1,1) bound.')
# A finite observation example, not a claim about realizability on a particular surface.
states=list(product((0,1),repeat=2))
def depth(rows):
    assert len(set(rows))==len(states)
    if any(all(len({p[0] for p,r in zip(states,rows) if r[j]==bit})==1
               for bit in (0,1))for j in (0,1)):return 1
    return 2
assert depth(states)==1 and depth([(x^y,y)for x,y in states])==2
print('Two bijective full codes; worst-case unit query depths for target x: 1 and 2.')
