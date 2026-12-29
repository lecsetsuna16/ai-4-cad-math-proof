"""Quadratic rails, exact dynamic covering. Coordinates i,j, x degree 2, y degree q."""
from fractions import Fraction as Q
from functools import lru_cache
from math import comb
from itertools import product,combinations
from pathlib import Path
import json
root=Path(__file__).resolve().parent
def gap(m,k,l):return m*(k+l-1)**2<=4*(m-1)*k*l
@lru_cache(None)
def chain(m):
    if m<2:return list(range(m+1))
    best=[[0]]
    for l in range(1,m+1):
        best.append(min((best[k]+[l] for k in range(l) if gap(m,k,l)),key=len))
    return best[m]
def rails(q):
    assert q>=2
    n=q+2;C=set();cuts=[]
    for j in range(n+1):
        # Necessary for the two sides of each horizontal layer
        C|={(0,j),(n,j)}
        for u in [0,1]:
            m=n-j if not u else j
            if m<3:continue
            for k,l in combinations(range(m+1),2):
                if not gap(m,k,l):
                    cuts.append(frozenset((n-i if u else i,j) for i in range(k+1,l)))
    # Vertical i=1 rail is degree q to q+1. Effective top row is an alias.
    C|={(1,j) for j in range(n-1)}
    C|={(n-1,j) for j in range(2,n+1)}
    if q==2:C-={(0,2),(n,2)}
    # Once q=2 the degree-2 horizontal rails j=2 are absent as well.
    C|={(1,0),(n-1,0),(1,n),(n-1,n)}
    G=[g for g in cuts if not g&C]
    return C,set(G)
def cheap(q):
    n=q+2
    return {(i,j) for j in range(n+1) for i in chain(n-j)}|{(n-i,n-j) for j in range(n+1) for i in chain(n-j)}
def price(q):
    n=q+2
    assert q>=3
    a=2*sum(len(chain(m)) for m in range(n+1))-(n+1)
    b=2*(n+1)+2+2*sum(len(chain(m))-2 for m in range(3,n+1))
    return b,a
if __name__=='__main__':
    for q in range(2,16):
        F,G=rails(q);Z=F|{next(iter(g)) for g in G if len(g)==1}
        print(q,'lower/upper',price(q) if q>=3 else (18,23),'forced',len(Z),'uncovered',len(cheap(q)-Z),len(cheap(q)), 'horizontal',chain(q+2))
        if q<6:print('remaining',set(product(range(q+3),repeat=2))-Z)
