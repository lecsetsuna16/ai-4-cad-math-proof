"""Exact initial Bernstein bounds and the analytic central cube for the six-moment certificate."""
from fractions import Fraction as Q
from math import comb,prod,lcm
from itertools import product,permutations
from pathlib import Path
from collections import defaultdict
import json
root=Path(__file__).resolve().parent
h0=Q('1.275612415126288767423313742567027')
h1=h0+Q(1,10**33)
lo=Q(-1276,1000);hi=Q(209,1000)
ds=(5,5,6,5,5)
shape=tuple(n+1 for n in ds)
size=prod(shape)
scale=2**46
den=2**24
def cubic(v):return 960*v**3-1680*v**2+1036*v-225
def mul(P,R):
    T=defaultdict(Q)
    for k,w in P.items():
        for a,b in R.items():T[tuple(sorted(k+a))]+=w*b
    return dict(T)
def build():
    assert cubic(1/h0**2)>0>cubic(1/h1**2)
    assert hi+h0>Q(1484,1000) and h1<-lo and Q(1484,2000)**2<3
    assert (3-Q(1484,2000)**2)**2<6
    # index 5 is a dummy variable integrated against unit Gaussian moments
    A={():Q(1)}
    for a in [(2,2,1,0,0),(0,2,1,0,0),(0,0,1,0,0),(0,0,-1,0,0),(0,0,-1,-2,0),(0,0,-1,-2,-2)]:
        A=mul(A,{():sum(a)*h0/2,(5,):Q(1),**{(j,):Q(c,2) for j,c in enumerate(a) if c}})
    F=defaultdict(Q)
    for k,w in A.items():
        z=k.count(5)
        F[tuple(i for i in k if i!=5)]+=w*[1,0,1,0,3,0,15][z]
    assert F[()]==cubic(1/h0**2)*h0**6/64
    G=defaultdict(Q)
    cert=json.loads((root/'shift.json').read_bytes())
    assert len(cert)==58
    for b,a,c in cert:
        for z,w in ((a,b),(c,-b)):
            assert 2<=len(z)<=5 and min(z)>=0 and max(z)<=4 and type(b)==int
            G[tuple(sorted(z))]+=Q(w,1000)
            G[tuple(sorted(4-i for i in z))]+=Q(w,1000)
    # Each translate class separately cancels, including distinct orientations.
    sums=defaultdict(Q)
    for k,w in G.items():sums[tuple(i-min(k) for i in k)]+=w
    assert all(t==0 for t in sums.values())
    for j in range(5):G[j,]=F[j,]
    assert sum(F[j,] for j in range(5))<-3-Q(1,10**24)
    # F(h),G(h) monomial l1 errors relative to h0 are < 10^-24.
    assert 15*6*Q(5,2)*9**5*(h1-h0)<Q(1,10**24)
    assert Q(1,10**24)*Q(13,10)**6*scale<1
    return dict(F),dict(G)
def det(M):
    n=len(M)
    return sum((-1)**sum(i>j for l,j in enumerate(p) for i in p[:l])*prod(M[i][j] for i,j in enumerate(p)) for p in permutations(range(n)))
def central(F,G):
    # Constant is exactly zero at the algebraic critical h, linear coefficients cancel identically.
    L=[Q(w,1000) for w in [-100,-80,135,-80,-100]]
    R=defaultdict(Q,G)
    for k,w in mul(F,{():Q(1),**{(i,):x for i,x in enumerate(L)}}).items():R[k]-=w
    mat=[[R[min(i,j),max(i,j)]/(1+(i!=j))-(Q(17,100) if i==j else 0) for i in range(5)] for j in range(5)]
    minors=[det([r[:n] for r in mat[:n]]) for n in range(1,6)]
    assert min(minors)>Q(1,10**6)
    err=sum(abs(v)*Q(1,1024)**(len(k)-2) for k,v in R.items() if len(k)>=3)
    assert err<Q(15,100) and sum(abs(w) for w in L)<1
    print('centre: minors of A-.17I positive; cubic+ tail < .15; coefficient error < 3e-24')
def tensor(P,sign):
    """Flatten coefficients on the original cube; lower G, upper F."""
    d=lcm(*(x.denominator for x in P.values()))
    T={tuple(k.count(i) for i in range(5)):int(v*d) for k,v in P.items() if v}
    for r,n in enumerate(ds):
        a=lcm(*(comb(n,j) for j in range(n+1)))
        M=[[sum(comb(k,j)*(-1276)**(k-j)*1485**j*1000**(n-k)*comb(i,j)*(a//comb(n,j)) for j in range(k+1)) for k in range(n+1)] for i in range(n+1)]
        Y=defaultdict(int)
        for k,v in T.items():
            assert k[r]<=n
            for i in range(n+1):Y[k[:r]+(i,)+k[r+1:]]+=v*M[i][k[r]]
        d*=a*1000**n;T=Y
    K=product(*(range(z) for z in shape))
    B=[-sign*((-sign*scale*T[t])//d-1) for t in K]
    assert len(B)==size and max(map(abs,B))<2**51
    return B
def initial():
    F,G=build();central(F,G)
    for j in range(5):G[j,j]=G.get((j,j),Q(0))-Q(1,100)
    return tensor(G,-1),tensor(F,1)
if __name__=='__main__':
    A,B=initial()
    print(size,min(A),max(A),min(B),max(B))
