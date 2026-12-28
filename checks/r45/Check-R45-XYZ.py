"""R44 to R45: sufficient bound for independent signed Euclidean pole offsets.
Run next to Check-R44-Seven.py. No network, CAD kernel or learned model.
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import runpy

s=runpy.run_path(str(Path(__file__).with_name("Check-R44-Seven.py")))
dot,cross=s["dot"],s["cross"]
def relaxed(n,pts,h):
    H=[(-1,0,0,0),(0,-1,0,0),(0,0,-1,0),(2,0,0,1),(0,2,0,1),(0,0,4,1),
       (9,9,-4,7),(-3,-3,1,-1)]
    for i,j in pts:
        assert s["legal"](i,j,n)
        p,q=h.numerator,h.denominator
        # d0(u,v)<=5+h, so (2-h)(au+bv)-c <= u^2+v^2+h.
        H.append(((2*q-p)*i*n,(2*q-p)*j*n,-q*n*n,(i*i+j*j)*q+p*n*n))
    out=set()
    for A,B,C in combinations(H,3):
        X,Y,Z=cross(B,C),cross(C,A),cross(A,B)
        den=dot(A,X)
        if den:
            v=tuple(F(A[3]*x+B[3]*y+C[3]*z,den) for x,y,z in zip(X,Y,Z))
            if all(dot(u,v)<=u[3] for u in H):out.add(v)
    assert out
    return out

def bound(n,pts,h):
    V=relaxed(n,pts,h)
    def valid(k):
        return all(s["bounded"](v,F(k,10**12)) for v in V)
    lo,hi=0,10**11
    assert valid(hi) and not valid(lo)
    while hi-lo>1:
        mid=(lo+hi)//2
        if valid(mid): hi=mid
        else: lo=mid
    return len(V),F(hi,10**12)

if __name__=="__main__":
    if not __debug__: raise RuntimeError("enable assertions")
    xy,h=F(1,32),F(1,4096)
    for name,n,pts in s['TABLES'][1:]:
        assert relaxed(n,pts,F(0))==s['vertices'](n,pts)
        size,t=bound(n,pts,h)
        upper_sq=(5+t+h)**2+2*xy**2
        cap=F(501,100)
        print(name,"relaxed vertices",size,"nominal excess <=",t,"um, squared margin",cap**2-upper_sq)
        assert upper_sq<=cap**2
        lo,hi=0,10**10
        while hi-lo>1:
            mid=(lo+hi)//2
            if (5+F(mid,10**12))**2>=upper_sq:hi=mid
            else: lo=mid
        print("certified upper bound (nm)",F(hi,10**9))
