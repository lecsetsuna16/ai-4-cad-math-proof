"""Discovery only. No local data. Search finite witness points, then prove continuous upper on subtriangles."""
from math import comb
from itertools import combinations,product
from fractions import Fraction as Q
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
if (root.parent.parent/'work'/'scipy20').is_dir():sys.path.append(str(root.parent.parent/'work'/'scipy20'))
import numpy as np
from scipy.optimize import linprog
from functools import lru_cache
import json
def c(n,k):return comb(n,k) if 0<=k<=n else 0
def row(i,j):
    if i+j>4:return row(4-i,4-j)[::-1]
    return [c(i,a)*c(j,b)*c(4-i-j,2-a-j+b) for a,b in product(range(3),repeat=2)]
R=[row(i,j) for i,j in product(range(5),repeat=2)]
A=np.array(R)/6
def H(r,s):
    L=[[1,-2,1],[0,2,-2],[0,0,1]]
    return [sum(L[a][i]*L[b][j]*r**i*s**j for i,j in product(range(3),repeat=2)) for a,b in product(range(3),repeat=2)]
def violated(S):
    X=A[list(S)];C=np.vstack((X,-X))
    for n in [8,12,21]:
        for u,v in product(range(n+1),repeat=2):
            b=H(Q(u,n),Q(v,n))
            a=linprog(-np.array(b,float),C,np.ones(len(C)),bounds=(None,None))
            if -a.fun>1.0000001:
                w=[int(round(y*10**8)) for y in a.x]
                D=[abs(sum(t*s for t,s in zip(x,w))) for x in R]
                d=6*sum(t*s for t,s in zip(b,w))
                K=frozenset(i for i,h in enumerate(D) if h>=d)
                assert K and not K.intersection(S) and d>0
                return K,[u,v,n,w]
        if n==8:break
def scan():
    # Starter set of orbits, all members checked independently
    W={}
    J=set(range(25))
    for i in J:
        a=violated(sorted(J-{i}))
        if a:W[a[0]]=a[1]
    F={list(k)[0] for k in W}
    print('forced',len(F),sorted(J-F),flush=True)
    for t in range(len(F),26):
        good=[]
        for Y in combinations(sorted(J-F),t-len(F)):
            S=F|set(Y)
            if not all(x&S for x in W):continue
            a=violated(sorted(S))
            if a:W[a[0]]=a[1]
            else:good.append(sorted(J-S))
        print(t,'survivors',good[:15],len(good),'witnesses',len(W),flush=True)
        if good:
            return dict(forced=sorted(F),cuts=list(W.values()),survive=good)
if __name__=='__main__':
    d=scan()
    (root/'lower.json').write_text(json.dumps(d),encoding='ascii')
