"""R50 independent extension. Lengths in mm. Only Python's standard library.
The point checks illustrate the exact whole-edge argument in the accompanying note.
"""
from fractions import Fraction as Q
from math import atan, degrees, factorial

def convolution(p, q):
    z = [Q(0)] * (len(p)+len(q)-1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            z[i+j] += a*b
    return z

def power(p, n):
    result = [Q(1)]
    for _ in range(n):
        result = convolution(result, p)
    return result

def derivative(p, order, x):
    return sum(a*x**(j-order)*Q(factorial(j), factorial(j-order))
               for j, a in enumerate(p) if j>=order)

def jets(k, position, width, height):
    # Physical chart (x,y), compare at y=0, with a consistent upward normal.
    t = power([0,4,-4], k)
    v = convolution(convolution([0,1], [Q(-1,2),1]), [1,-1])
    p = [432*a for a in power(v,2)]
    return tuple(height*derivative(p,i,position)*derivative(t,j,Q(0))/width**j
                 for i,j in [(0,0),(1,0),(0,1),(2,0),(1,1),(0,2)])

def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    h, delta = Q(1,100), Q(1,10000)
    for k in (1,2,3):
        for x in (Q(0),Q(1,2),Q(1)):
            assert not any(jets(k,x,h,delta))
        x = Q(1,4)
        r = x/(2-x)
        assert 2*r/(1+r)==x and r==Q(1,7)
        z,zx,zy,zxx,zxy,zyy = jets(k,x,h,delta)
        assert z==zx==zxx==0
        if k==1:
            assert zy==Q(243,6400)
            print("k=1, G0 only. slope",zy,"normal angle (deg)",degrees(atan(float(zy))))
        elif k==2:
            assert zy==zxy==0 and zyy==Q(243,8)
            print("k=2, G1 only. transverse normal curvature jump (1/mm)",zyy)
        else:
            assert zy==zxy==zyy==0
            print("k=3, G2 control, all derivatives through second order vanish along seam.")
    assert jets(1,x,h/2,delta)[2]==2*jets(1,x,h,delta)[2]
    assert jets(2,x,h/2,delta)[5]==4*jets(2,x,h,delta)[5]
    print("PASS: all three pass the same three sample-point tests.")

if __name__=="__main__":
    main()
