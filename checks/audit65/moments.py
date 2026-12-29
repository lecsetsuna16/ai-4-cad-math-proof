"""Direct exact moment tests, without the R65 modules. Phase intervals and finite facets."""
from itertools import combinations
from math import prod,comb
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json,sys
if not __debug__:raise RuntimeError('assertions required')
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'data'
def times(A,r):
    return [a-r*b for a,b in zip([0]+A,A+[0])]
def expect(A,r,v):
    # Normal raw moments by integration by parts.
    M=[1,r]
    for j in range(2,len(A)):M.append(r*M[-1]+(j-1)*v*M[-2])
    return sum(a*b for a,b in zip(A,M))
def B(v):return 960*v**3-1680*v**2+1036*v-225
def grid():
    left,right=F(61,100),F(62,100)
    assert B(left)<0<B(right) and 960*left>560
    # B'(v)=56+2880(v-7/12)^2 and outer weights by polynomial unisolvence.
    for v in range(4):assert 2880*v*v-3360*v+1036==56+2880*(v-F(7,12))**2
    weights=[]
    for i in range(-3,4):
        A=[F(1)]
        for j in range(-3,4):
            if i!=j:A=[a/(i-j) for a in times(A,j)]
        weights.append(A)
        if abs(i)==3:
            for r in range(-3,4):
                for v in range(4):
                    t=r+F(i,6)
                    assert 720*64*expect(A,r,v)==64*t**6+(960*v-560)*t**4+(2880*v**2-3360*v+1036)*t**2+B(v)
        else:
            # Evaluate a shifted power expansion on 64 separate rectangles.
            lo=1
            for k in range(64):
                x=F(2*k-63,128);v=F(123,200)
                C={}
                for n,z in enumerate(A):
                    for l in range(n//2+1):
                        m=n-2*l
                        c=z*comb(n,m)*prod(range(1,2*l,2))
                        for a in range(m+1):
                            for b in range(l+1):
                                C[a,b]=C.get((a,b),0)+c*comb(m,a)*x**(m-a)*comb(l,b)*v**(l-b)
                assert C[0,0]==expect(A,x,v)
                lo=min(lo,C[0,0]-sum(abs(c)/128**a/200**b for (a,b),c in C.items() if a+b))
            assert lo>0
            print('inner weight',i,'lower bound',lo)
    for a in range(7):
        for j in range(7):assert sum(i**a*w[j] for i,w in zip(range(-3,4),weights))==int(a==j)
    print('all seven weights, outer formulas and B passed')
    # The coefficient of the first-order angle change equals zero by reflection.
    roots=[F(i,2) for i in (-5,-3,-1,1,3,5)]
    T=[F(1)]
    for i in roots:T=times(T,i)
    assert T[1::2]==[0,0,0]
    for v in range(4):assert expect(T,0,v)*64==B(v)
    for v in range(3):
        d=0
        for i in roots:
            W=[F(1)]
            for j in roots:
                if j!=i:W=times(W,j)
            d+=i*i*expect(W,0,v)
        assert d==0
grid()
# E[(K-a)P(K)] = (mx-a)*f+x(1-x)f', f=E[P(K)].
# Check sign via the positive quadrant after x=(l+rt)/(d+dt).
def sign(A,l=0,r=1,d=1,depth=0):
    W=A[-1:]
    for j,c in enumerate(reversed(A[:-1]),1):
        V=[c*d**j*comb(j,i) for i in range(j+1)]
        for i,z in enumerate(W):V[i]+=l*z;V[i+1]+=r*z
        W=V
    if min(W)>=0:return True
    if min(W[0],W[-1],sum(W))<0:return False
    if depth==0:return all(sign(A,j,j+1,6,depth+1) for j in range(6))
    if depth>=35:raise ArithmeticError((A,l,r,d))
    return sign(A,2*l,l+r,2*d,depth+1) and sign(A,l+r,2*r,2*d,depth+1)
@lru_cache(None)
def safe(m,roots,sgn):
    A=[sgn]
    for a in roots:
        V=[0]*(len(A)+1)
        for i,c in enumerate(A):V[i]+=(i-a)*c;V[i+1]+=(m-i)*c
        A=V
    return sign(A)
def configs(S,k):
    # Construct all sign-compatible facets by choosing gaps between consecutive roots.
    # For an increasing chain of root positions a_i, an excluded position can
    # follow root i only if sgn*(-1)^(k-i) is positive. Place all nonroots freely.
    n=len(S)
    for sgn in (1,-1):
        free=[j for j in range(k+1) if sgn*(-1)**(k-j)>0]
        from itertools import combinations_with_replacement
        for separators in combinations_with_replacement(range(n-k+1),len(free)-1):
            walls=(0,)+separators+(n-k,)
            steps={j:walls[u+1]-walls[u] for u,j in enumerate(free)}
            i=0;R=[]
            for j in range(k):
                i+=steps.get(j,0);R.append(S[i]);i+=1
            yield tuple(R),sgn
def ok(m,S,k):
    return len(S)>k and all(safe(m,p,sg) for p,sg in configs(S,k))
def supports(m,k):
    forced={i for i in range(m+1) if min(i,m-i)<k}
    opt=sorted(set(range(m+1))-forced)
    for c in range(len(opt)+1):
        for z in combinations(opt,c):yield tuple(sorted(forced.union(z)))
counts=0
for k in (3,5,7,9):
    count=0
    for m in range(k,min(20,2*k+4)+1):
        for S in supports(m,k):
            assert ok(m,S,k)==(ok(m-1,S[:-1],k-1) and ok(m-1,tuple(i-1 for i in S[1:]),k-1))
            count+=1
    print('odd',k,count);counts+=count
assert counts==224
rows=json.loads((root/'small.json').read_bytes())
assert [r[0] for r in rows]==list(range(6,21))
nc=0
for m,t,b,f,s in rows:
    valid=[]
    for S in supports(m,6):
        nc+=1
        if ok(m,S,6):valid.append(S)
    assert (min(map(len,valid)),sum(len(s0)==t for s0 in valid),len(valid))==(t,b,f)
    assert len(s)==t and tuple(s) in valid
print('PASS: odd checks',counts,'sixth-order supports',nc,'distinct facet tests',safe.cache_info().misses)
