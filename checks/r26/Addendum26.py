"""Independent addendum for Research-25 section 4.1 (three-piece chart).
Run python -B R25_chart13_check.py (Python 3.10+, standard library).
Verifies the new lower bound by exact integer comparisons, plus the middle
strip used by the paper's upper bound. No source file or network required.
"""
from fractions import Fraction as F
from math import isqrt
if not __debug__:
    raise RuntimeError("Please run without -O.")
D = 10**12
P = (3476401420024, 3593693387983)
Q = (3476401636121, 3593693619065)
OLD = ((3476321511798, 3593770685034), (3476321767708, 3593770718529))
G = D // 10**7
assert min(P) >= 3*D and max(Q) <= 4*D
assert all(a < b for a, b in zip(P, Q))
s, t = (x*x+y*y for x, y in (P, Q))
assert s < (5*D-G)**2 and t > (5*D+G)**2

def U(i, j, n):
    # Return 9*n^3 times the physical U coordinate, exactly.
    if 2*i <= n:
        return i*(8*n*n+2*j*j)
    if 16*i <= 15*n:
        return n*(8*n*i+j*j)
    return 9*n**3-(n-i)*(24*n*n-16*j*j)

def original_formula(i,j,n):
    u,v=F(i,n),F(j,n)
    if u<=F(1,2):
        return u*(8+2*v*v)/9
    if u<=F(15,16):
        return (8*u+v*v)/9
    return 1-(1-u)*(24-16*v*v)/9

def codes(i,j,n,xy):
    return tuple(round(a*original_formula(i,j,n)/D) for a in xy)

def row_test(p):
    n=2**p
    den=9*n**3
    closest=None
    for j in range(1,n):
        # Each row is strictly increasing from 0 to 1; verify both seams.
        assert U(n//2,j,n)==n*(8*n*(n//2)+j*j)
        assert U(15*n//16,j,n)==den-(n//16)*(24*n*n-16*j*j)
        assert 8*n*n+2*j*j>0 and 24*n*n-16*j*j>0
        for a,b in zip(P,Q):
            for h in (1,3,5,7):
                # First crossing of the upper member at level h/2.
                cut=h*den*D
                lo,hi=0,n
                while hi-lo>1:
                    m=(lo+hi)//2
                    if 2*b*U(m,j,n)<cut:
                        lo=m
                    else:
                        hi=m
                assert 2*b*U(lo,j,n)<cut
                if hi<n:
                    gap=2*a*U(hi,j,n)-cut
                    assert gap>0,(h,hi,j,a,b)
                    closest=gap if closest is None else min(gap,closest)
    return (n-1)**2,closest

def upper_check():
    n=2**14
    # Verify the full residue period by direct enumeration, independently
    # of the algorithm for selecting a representative in the R25 manuscript.
    js=range(2,n,4)
    assert {j*j%(8*n) for j in js}==set(range(4,8*n,32))
    first=(9*n*n*5//8-4+31)//32
    last=(9*n*n*5//6-4)//32
    assert last-first+2<=2**24
    # For every target in this interval, the address i satisfies these
    # bounds independently of the representative j. It is in the middle chart.
    assert F(9*F(5,8)-1,8)==F(37,64)>F(1,2)
    assert F(9*F(5,6),8)==F(15,16)<1
    w=F(32,9*n*n)
    assert 2*(F(32,5)*w)**2 < F(1,1000)**2
    err=w*(37*F(5001,1000)**2-288)/(7*F(4999,1000)*F(5,2))
    assert err<F(1,10**7)
    return float(err)

def main():
    for i in (1123,3369):
        assert codes(i,6958,8192,OLD[0])!=codes(i,6958,8192,OLD[1])
    count,gap=row_test(13)
    print("PASS exact row bounds covering",count,"interior UV addresses; positive integer slack",gap)
    # This one extra bit is enough to distinguish this particular pair too.
    n=2**14
    for j in range(1,n):
        for a,b in zip(P,Q):
            for h in (1,3,5,7):
                lo,hi=0,n
                cut=h*9*n**3*D
                while hi-lo>1:
                    m=(lo+hi)//2
                    if 2*b*U(m,j,n)<cut:lo=m
                    else:hi=m
                if hi<n and 2*a*U(hi,j,n)<cut<2*b*U(hi,j,n):
                    first=codes(hi,j,n,P)
                    second=codes(hi,j,n,Q)
                    assert first!=second
                    print("PASS p14 separator",hi,j,first,second,"(X,Z)")
                    print("PASS p14 middle-strip check, critical diameter bound",upper_check())
                    print("E scaled by 10^18, rounded down:",isqrt(s*10**12),isqrt(t*10**12))
                    return
    raise AssertionError("No separator found")
if __name__=='__main__':
    main()
