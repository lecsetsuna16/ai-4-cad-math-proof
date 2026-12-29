"""Check exact cuts implied by the layer theorem. No floating optimizer.
Can run alone for large q. Reads no fitted certificates."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
root=Path(__file__).resolve().parent
def slack(m,i,j):
    return 4*(m-1)*i*j-m*(i+j-1)**2
@lru_cache(None)
def greedy(m):
    if m<=1:return tuple(range(m+1))
    a=[0]
    while a[-1]<m:
        k=a[-1];t=k+1
        assert slack(m,k,t)>=0
        while t<m and slack(m,k,t+1)>=0:t+=1
        a.append(t)
    return tuple(a)
def layers(q):
    assert q>=3
    n=q+2
    L=[{(k,j)} for k in [0,n] for j in range(n+1)]
    L.extend([{(1,n-2)},{(n-1,2)}])
    for m in range(3,n+1):
        G=greedy(m)
        for i,j in zip(G,G[1:-1]):
            assert slack(m,i,j+1)<0
            S={(u,n-m) for u in range(i+1,j+1)}
            L.extend([S,{(n-x,n-y) for x,y in S}])
    assert sum(map(len,L))==len(set().union(*L))
    return L
def bounds(q):
    n=q+2
    a=2*sum(len(greedy(m)) for m in range(n+1))-n-1
    return a-(n-1),a
def one_element(q):
    n=q+2
    C={(i,j) for i in [0,n] for j in range(n+1)}
    C|={(1,n-2),(n-1,2)}
    for m in range(3,n+1):
        for a in [1,m-1]:
            assert slack(m,a-1,a+1)<0
            C|={(a,n-m),(n-a,m)}
        for t in range(2,m-1):
            assert slack(m,t-1,t+1)>=0
    assert len(C)==6*q+8
    return C
def check_table(q,S):
    n=q+2
    C={divmod(i,n+1) for i in S}
    L=layers(q)
    assert all(len(H&C)==1 for H in L) and len(S)==bounds(q)[0]==len(L)
    assert one_element(q)<=C
def run():
    for m in range(2,81):
        D=[1]
        for j in range(1,m+1):
            D.append(min(1+D[i] for i in range(j) if slack(m,i,j)>=0))
        assert D[-1]==len(greedy(m))
    for q in range(3,41):
        assert len(layers(q))==bounds(q)[0]
        one_element(q)
    for q in (3,4,5,6,7,8,16,64,256,1024):
        print('q',q,'forced',6*q+8,'range',bounds(q))
    # Formula for any missing contiguous alternating block on the diagonal checked
    # by Bernstein coefficients on the split half, as a cross-check of the Taylor proof.
    from math import comb
    for n in range(2,35):
        for a in range(n+1):
            for t in range(a,n+1,2):
                for i in range(n+1):
                    assert sum((-1)**(j-a)*comb(i,j) for j in range(a,min(i,t)+1))>=0
    print('layer and alternating tests PASS')
if __name__=='__main__':
    assert __debug__
    run()
