"""Rational interval replay, Python >=3.10 stdlib. No CAD kernel or ML dependencies.
The counterexample concerns the chord-ratio rule in isolation.
"""
from fractions import Fraction as F
from math import factorial
if not __debug__: raise RuntimeError('Run with assertions on')

# Machin's formula and alternating series bound pi, then 0 < x < 1.
def atan_bounds(n):
    s=sum(F((-1)**i,(2*i+1)*n**(2*i+1)) for i in range(16))
    return s,s+F(1,33*n**33)
a,b=atan_bounds(5)
c,d=atan_bounds(239)
lo,hi=16*a-4*d,16*b-4*c
assert F(314159,100000)<lo<hi<F(314160,100000)

def series(x,n,k):
    return sum((-1)**i*x**(2*i)/factorial(2*i+k) for i in range(n))
def bounds(sides):
    # sinc and cos decrease on this interval. The 8-term alternating
    # sum is a lower bound and the 9-term sum is an upper bound.
    x,y=lo/sides,hi/sides
    assert 0<x<y<1
    tau=(series(y,8,1),series(x,9,1))
    cos=(series(y,8,0),series(x,9,0))
    err=(1000*(1-cos[1]),1000*(1-cos[0]))
    return tau,cos,err
for n in (20,32,33,40):
    tau,cs,e=bounds(n)
    assert tau[0]>F(995,1000)
    print(n,'sides; ratio %.12f; max error %.9f um'%(tau[0],e[1]))
    if n==20:
        assert F('12.31165') < e[0] <= e[1] < F('12.31167')
        # Center angle lies along +X. Chord is vertical. On the ray,
        # the inscribed polygon ends at cos(pi/20) but the circle ends at 1.
        assert cs[1]<F(994,1000)<1
        print('Test point (0.994,0) mm: inside original circular hole, outside polygonal hole.')
    if n==32:
        assert e[1]<5 and e[0]+F('0.196632')>5
    if n==33:
        assert e[1]+F('0.196632')<5
    if n==40:
        assert e[1]<F('3.083')
print('PASS. The 0.196632 um addend is an illustrative model-error allowance only.')
