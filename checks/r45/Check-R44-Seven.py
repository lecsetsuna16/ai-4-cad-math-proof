"""Independent upper certificates for the family in Research-44, equation (1).
Use Python 3.11+ with assertions. No imported search, CAD kernel or geometry code.
"""
from itertools import combinations
from fractions import Fraction as F

TABLES = [
    ('published',64,[(19,19),(4,27),(27,4),(8,16),(16,8),(13,25),(25,13)]),
    ('six-bit',64,[(20,20),(3,26),(26,3),(9,17),(17,9),(12,28),(28,12)]),
    ('eight-bit',256,[(80,80),(13,105),(105,13),(36,68),(68,36),(49,111),(111,49)]),
]

def legal(i,j,n):
    return (0<=i<=n and 0<=j<=n and
            16*((4*i-n)**2+(4*j-n)**2)>=n*n and
             9*((4*i-3*n)**2+(4*j-2*n)**2)>=n*n)

def cross(u,v):
    a,b,c=u[:3]
    x,y,z=v[:3]
    return b*z-c*y,c*x-a*z,a*y-b*x

def dot(u,v):
    return sum(x*y for x,y in zip(u[:3],v[:3]))

def vertices(n,pts):
    # Rows A,B,C,D mean A*a+B*b+C*c <= D. Close strict rows for maximization.
    H=[(-1,0,0,0),(0,-1,0,0),(0,0,-1,0),(2,0,0,1),(0,2,0,1),
       (0,0,4,1),(9,9,-4,7),(-3,-3,1,-1)]
    H.extend((2*n*i,2*n*j,-n*n,i*i+j*j) for i,j in pts)
    # This strictly feasible anchor permits approximation of closed vertices
    # by legal points. Thus the same supremum applies to the original domain.
    anchor=(F(1,4),F(1,4),F(3,16))
    assert all(dot(u,anchor)<u[3] for u in H)
    out=set()
    for A,B,C in combinations(H,3):
        X,Y,Z=cross(B,C),cross(C,A),cross(A,B)
        denom=dot(A,X)
        if denom:
            v=tuple(F(A[3]*x+B[3]*y+C[3]*z,denom) for x,y,z in zip(X,Y,Z))
            if all(dot(k,v)<=k[3] for k in H):
                out.add(v)
    return out

def bounded(v,t):
    # For a vertex, the shifted peak center is always in [0,1/2]^2.
    # The second hole at (3/4,1/2) cannot contain that center.
    a,b,c=v
    x,y=(1-t/2)*a,(1-t/2)*b
    assert 0<=x<=F(1,2) and 0<=y<=F(1,2)
    excess=x*x+y*y-t-c
    if excess<=0:
        return True
    r2=F(1,256)
    d2=(x-F(1,4))**2+(y-F(1,4))**2
    if d2>=r2:
        return False
    A=r2+d2-excess
    return A>=0 and A*A>=4*r2*d2

def bracket(n,pts):
    assert len(pts)==len(set(pts))==7 and all(legal(i,j,n) for i,j in pts)
    V=vertices(n,pts)
    # Fine rational bracket at 10^-12 micrometres.
    def valid(k):
        return all(bounded(v,F(k,10**12)) for v in V)
    lo,hi=0,10**10
    assert V and valid(hi) and not valid(lo)
    while hi-lo>1:
        mid=(lo+hi)//2
        if valid(mid):
            hi=mid
        else:
            lo=mid
    return len(V),lo,hi

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for key,n,pts in TABLES:
        count,lo,hi=bracket(n,pts)
        print(key,n,count,'vertices, loss in nm: (%d, %d] / 10^9' % (lo,hi))
        if key=='six-bit':assert hi<=9231000000
        if key=='eight-bit':assert hi<=9000000000
