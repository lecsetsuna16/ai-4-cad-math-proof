"""Independent raw-moment, signed-root and exact Sturm tests for univariate certificates."""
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
    P=strip(list(map(Q,A)))
    if not P:return True
    while not P[0]:P.pop(0)
    while sum(P)==0:
        # Divide out 1-x
        P.pop()
        for i in range(1,len(P)):P[i]+=P[i-1]
    if P[0]<0 or sum(P)<0:return False
    if all(sum(P[j]*Q(comb(i,j),comb(4,j)) for j in range(min(i+1,len(P))))>=0 for i in range(5)):return True
    return odd(P,Q(0),Q(1))==0
def ordinary(m,R,s):
    a,b,c,d=R
    p1=-a*b*c-a*b*d-a*c*d-b*c*d
    p2=sum(u*v for u,v in combinations(R,2))
    p3=-sum(R)
    return (s*a*b*c*d,s*m*(p1+p2+p3+1),s*m*(m-1)*(p2+3*p3+7),
            s*m*(m-1)*(m-2)*(p3+6),s*m*(m-1)*(m-2)*(m-3))
@lru_cache(None)
def ok(m,R,s):return nonneg(ordinary(m,R,s))
def full(m,S):
    l=len(S)
    if 0 not in S or m not in S or l<5:return False
    # Every adjacent pair of disjoint edges of the cyclically closed node list.
    for i in range(l):
        for j in range(i+2,l):
            if i==0 and j==l-1:continue
            R=(S[i],S[i+1],S[j],S[(j+1)%l])
            if not ok(m,R,-1 if j==l-1 else 1):return False
    return True
def direct(m,R,s,x):
    x=Q(x)
    return sum(s*prod(t-u for u in R)*comb(m,t)*x**t*(1-x)**(m-t) for t in range(m+1))
def small():
    rows=json.loads((home/'small.json').read_bytes())
    assert [d['m'] for d in rows]==list(range(4,21))
    N=0
    for r in rows:
        m=r['m'];cuts=[]
        for R,s,x in r['cuts']:
            assert direct(m,R,s,x)<0
            cuts.append(sum(1<<k for k in range(m+1) if s*prod(k-y for y in R)<0))
        force={k for k in range(m+1) if min(k,m-k)<4}
        for k in force:
            j=min(k,m-k)
            P=[comb(i,j)*(i-j-1) for i in range(m+1)]
            if k!=j:P.reverse()
            assert [i for i,z in enumerate(P) if z<0]==[k]
            x=Q(1,2*(m-j))
            if k!=j:x=1-x
            assert sum(z*comb(m,i)*x**i*(1-x)**(m-i) for i,z in enumerate(P))<0
        Z=sorted(set(range(m+1))-force);T=[]
        for mask in range(1<<len(Z)):
            S=sorted(force|{k for i,k in enumerate(Z) if mask>>i&1})
            U=sum(1<<k for k in S)
            verdict=full(m,S);N+=1
            assert verdict==all(U&X for X in cuts)
            if verdict:T.append(S)
        cost=min(map(len,T))
        assert r['opt'] in T and cost==len(r['opt'])
        assert r['nopt']==sum(len(S)==cost for S in T) and r['valid']==len(T)
        print('m,opt,nopt,valid',m,cost,r['nopt'],len(T))
    print('subsets after mandatory positions',N)
def examples():
    S=(*range(7),10,*range(14,21))
    def G(i,j):return 4*18*i*j-19*(i+j-1)**2
    assert [G(i,j) for i,j in [(6,10),(5,9),(10,14),(9,13)]]==[45,29,29,45]
    assert all((b==20 or G(a,b)>=0) and (not a or G(a-1,b-1)>=0) for a,b in zip(S,S[1:]))
    assert direct(20,(6,10,10,14),1,Q(1,2))==Q(-15,2) and not full(20,S)
    S=(0,1,2,3,6,7,8,9)
    assert all(ok(9,(a,b,b,c),1) for a,b,c in zip(S,S[1:],S[2:]))
    assert direct(9,(0,1,3,6),1,Q(1,4))==Q(-27,16) and not full(9,S)
    assert ordinary(12,(0,1,4,7),1)==(0,0,1320,-7920,11880)
    assert ok(12,(0,1,4,7),1)
    print('cubic but not quartic at 20, all triples insufficient at 9, tangency at 12 PASS')
def practical():
    from Design63 import path,lower
    S=path(1000,3)
    L=[i for i in S if i<=500]
    assert (L[-2],L[-1])==(466,490) and S[len(L)]-490>=20
    S=sorted(set(L)|{1000-i for i in L})
    assert len(S)==88 and all(prod(i-z for z in [466,490,510,534])>=0 for i in S)
    assert direct(1000,(466,490,510,534),1,Q(1,2))==-11025
    M=json.loads((home/'finite.json').read_bytes())
    for key,G in M.items():
        m=int(key)
        assert G[0]==0 and G[-1]==m and G==sorted(set(G))
        count=0;w=6 if m<=68 else 4
        for i,(a,b) in enumerate(zip(G,G[1:])):
            j=min(max(i-(w-1),0),len(G)-2*w)
            S=G[j:j+2*w]
            assert S[0]<=a<b<=S[-1]
            for r,s in combinations(range(len(S)),2):
                if s-r in (1,len(S)-1):continue
                R=(S[r],S[r+1],S[s],S[(s+1)%len(S)])
                A=ordinary(m,R,(-1 if s==len(S)-1 else 1))
                T=[(b-a)**l*sum(A[j]*comb(j,l)*a**(j-l)*m**(4-j) for j in range(l,5)) for l in range(5)]
                assert nonneg(T)
                count+=1
        L=lower(m,True)
        assert L[0]==3 and L[-1]==m-3
        for a,c in zip(L,L[1:]):
            valid=lambda z:m*(z-a)**2<=3*(a+z)*(2*m-a-z)+6*m
            assert valid(c) and (c==m-3 or not valid(c+1))
        assert lower(m)==6+2*(len(L)-1)
        if m>68:print('integer lower, local upper, signs',m,lower(m),len(G),count)
    print('symmetric splice failure and local intervals PASS')
if __name__=='__main__':examples();small();practical()
