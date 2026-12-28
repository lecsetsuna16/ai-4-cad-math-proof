"""A surface-level test. Exact rational geometry and algebraic fusion only.
No neural inference, OpenCascade, CAD files, or third-party code is needed.
"""
from fractions import Fraction as Q
from itertools import product

R,S=Q(1,4),Q(3,4)
W=Q(3,4)
# Each Euclidean pole (i,j) has height in micrometres; X and Y equal i,j mm.
def knots(r):
    return [0,0,0,r,1,1,1]

def basis(r,x):
    if x==1:
        return [Q(0),Q(0),Q(0),Q(1)]
    t=knots(r)
    v=[Q(l<=x<h) for l,h in zip(t,t[1:])]
    for p in [1,2]:
        v=[((x-t[i])*v[i]/(t[i+p]-t[i]) if t[i+p]!=t[i] else 0)
           +((t[i+p+1]-x)*v[i+1]/(t[i+p+1]-t[i+1]) if t[i+p+1]!=t[i+1] else 0)
           for i in range(len(v)-1)]
    assert len(v)==4 and min(v)>=0 and sum(v)==1
    return v

def z(r,s,u,v):
    a=basis(r,u)
    b=basis(s,v)
    numerator=denominator=Q(0)
    for i,j in product(range(4),repeat=2):
        c=a[i]*b[j]*(W if i==1 else 1)
        numerator+=c*(8 if i==1 else 0)
        denominator+=c
    return numerator/denominator

# Each branch is quadratic. Three distinct evaluations plus continuity on each
# side give the polynomial identity for N_{1,2}; no grid-only peak argument.
for r,s in [(R,S),(S,R)]:
    for u in [0*r,r/2,r,(1+r)/2,Q(1)]:
        left=2*u/r-(1+r)*u*u/(r*r)
        right=(1-u)**2/(1-r)
        if u<=r:
            assert basis(r,u)[1]==left
        if u>=r:
            assert basis(r,u)[1]==right
    # The first branch peaks at u=r/(1+r); the second decreases from 1-r.
    u=r/(1+r)
    assert u<r and basis(r,u)[1]==1/(1+r)>1-r
    # z = 8*W*b/(1+(W-1)*b), increasing in b for W>0.
    peak=8*W/(W+r)
    for v in (0*r,s/2,s,(1+s)/2,Q(1)):
        assert z(r,s,u,v)==peak
    assert peak==(6 if r==R else 4)
    print("u knot",r,"v knot",s,"u peak",u,"height (um)",peak,"pass <= 5",peak<=5)

# Symbolic input pairs to a shared function f used only as f(U)+f(V).
# With the same control tensor and mask, the unordered terms agree.
assert sorted((knots(R),knots(S)))==sorted((knots(S),knots(R)))
assert (knots(R),knots(S))!=(knots(S),knots(R))
print("PASS exact geometry. Swapping leaves unordered knot inputs unchanged.")
