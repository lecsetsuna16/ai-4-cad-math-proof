"""Finite facet enumeration for fixed degrees using Newton differences and real-root counts."""
from fractions import Fraction as Q
from itertools import product,combinations
from functools import lru_cache
from math import prod,comb
from pathlib import Path
import json
home=Path(__file__).resolve().parent
def strip(A):
    A=list(A)
    while A and A[-1]==0:A.pop()
    return A
def rem(A,B):
    R=list(A)
    while len(R)>=len(B):
        t=R[-1]/B[-1]
        for i in range(1,len(B)+1):R[-i]-=t*B[-i]
        R=strip(R)
    return [-x for x in R]
def var(v):
    S=[x>0 for x in v if x];return sum(a!=b for a,b in zip(S,S[1:]))
def odd(A,a,b):
    # Count odd multiplicities via N(P)-N(gcd(P,P'))+... . No boundary roots.
    if len(A)<2:return 0
    C=[A,[i*x for i,x in enumerate(A) if i]]
    while True:
        R=rem(C[-2],C[-1])
        if not R:break
        C.append(R)
    changes=lambda y:var([sum(t*y**i for i,t in enumerate(r)) for r in C])
    return changes(a)-changes(b)-odd(C[-1],a,b)
def nonneg(A):
    n=len(A)-1;P=strip(list(map(Q,A)))
    if not P:return True
    while not P[0]:P.pop(0)
    while sum(P)==0:
        # Divide out 1-x
        P.pop()
        for i in range(1,len(P)):P[i]+=P[i-1]
    if P[0]<0 or sum(P)<0:return False
    if all(sum(P[j]*Q(comb(i,j),comb(n,j)) for j in range(min(i+1,len(P))))>=0 for i in range(n+1)):return True
    return odd(P,Q(0),Q(1))==0
def directpower(m,R,s):
    # At no point is the factor T or m-T removed.
    B=[s*prod(k-r for r in R) for k in range(len(R)+1)]
    A=[]
    while B:
        A.append(B[0]*comb(m,len(A)))
        B=[v-u for u,v in zip(B,B[1:])]
    return tuple(A)
@lru_cache(None)
def ok(m,R,s):return nonneg(directpower(m,R,s))
def pairs(S,k):
    if k==0:
        yield ()
        return
    for i in range(len(S)-2*k+1):
        for t in pairs(S[i+2:],k-1):
            yield S[i:i+2]+t
def tests(S,n):
    if n%2:
        for R in pairs(S[1:],n//2):yield S[:1]+R,1
        for R in pairs(S[:-1],n//2):yield R+S[-1:],-1
    else:
        for R in pairs(S,n//2):yield R,1
        for R in pairs(S[1:-1],n//2-1):yield S[:1]+R+S[-1:],-1
def full(m,S,n):
    return len(S)>=n+1 and S[0]==0 and S[-1]==m and all(ok(m,R,s) for R,s in tests(S,n))
def choices(m,n):
    req={k for k in range(m+1) if min(k,m-k)<n}
    V=sorted(set(range(m+1))-req)
    for v in range(1<<len(V)):
        yield tuple(sorted(req|{u for i,u in enumerate(V) if v>>i&1}))
def build():
    ans=[];comparisons=0
    for n in (3,5,7,9):
        for m in range(n, min(20,2*n+4)+1):
            for S in choices(m,n):
                assert full(m,S,n)==(full(m-1,S[:-1],n-1) and full(m-1,tuple(k-1 for k in S[1:]),n-1))
                comparisons+=1
    print('direct odd comparisons',comparisons)
    for m in range(6,21):
        Z=[S for S in choices(m,6) if full(m,S,6)]
        best=min(map(len,Z));opt=[S for S in Z if len(S)==best]
        ans.append([m,best,len(opt),len(Z),list(opt[0])])
    print('m, minimum, optimal sets, feasible sets', [r[:4] for r in ans])
    return ans
if __name__=='__main__':
    A=build()
    path=home/'small.json'
    if path.exists():
        assert json.loads(path.read_bytes())==A
        print('small layer certificate PASS')
    else:
        with path.open('x',encoding='ascii') as f:json.dump(A,f,indent=1)
