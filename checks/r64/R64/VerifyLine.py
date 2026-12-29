"""Direct five-root test via Newton differences and Sturm chains. No shifted criterion for verdicts."""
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
    if all(sum(P[j]*Q(comb(i,j),comb(5,j)) for j in range(min(i+1,len(P))))>=0 for i in range(6)):return True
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
def roots5(S):
    # Return every endpoint and two disjoint adjacent pairs of remaining nodes.
    for s in [1,-1]:
        t=S[0] if s==1 else S[-1]
        R=S[1:] if s==1 else S[:-1]
        for i in range(len(R)-1):
            for j in range(i+2,len(R)-1):yield (t,R[i],R[i+1],R[j],R[j+1]),s
def full5(m,S):
    return (len(S)>=6 and S[0]==0 and S[-1]==m and
            all(ok(m,R,s) for R,s in roots5(S)))
def full4(m,S):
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
def masks(m,d):
    force={k for k in range(m+1) if min(k,m-k)<d}
    for k in force:
        j=min(k,m-k)
        P=[comb(i,j)*(i-j-1) for i in range(m+1)]
        if k!=j:P.reverse()
        assert [i for i,z in enumerate(P) if z<0]==[k]
        x=Q(1,2*(m-j))
        if k!=j:x=1-x
        assert sum(z*comb(m,i)*x**i*(1-x)**(m-i) for i,z in enumerate(P))<0
    Z=sorted(set(range(m+1))-force)
    for mask in range(1<<len(Z)):
        yield tuple(sorted(force|{k for i,k in enumerate(Z) if mask>>i&1}))
def small():
    rows=json.loads((home/'small.json').read_bytes())
    assert [d['m'] for d in rows]==list(range(5,23))
    N=N4=0
    for r in rows:
        m=r['m'];cuts=[];M=m-1
        for R,s,x in r['cuts']:
            assert len(R)==5 and direct(m,R,s,x)<0
            cuts.append(sum(1<<k for k in range(m+1) if s*prod(k-y for y in R)<0))
        T=[]
        for S in masks(m,5):
            U=sum(1<<k for k in S)
            verdict=full5(m,S);N+=1
            assert verdict==all(U&X for X in cuts)
            if verdict:T.append(S)
        cost=min(map(len,T))
        assert tuple(r['opt']) in T and cost==len(r['opt'])
        assert r['nopt']==sum(len(S)==cost for S in T) and r['valid']==len(T)
        # Separate independent comparison, after the verdicts were obtained.
        good4=set()
        for S in masks(M,4):
            N4+=1
            if full4(M,S):good4.add(S)
        assert tuple(r['four']) in good4 and len(r['four'])==min(map(len,good4))
        assert set(T)=={S for S in masks(m,5) if S[:-1] in good4 and tuple(k-1 for k in S[1:]) in good4}
        shortest=[S for S in good4 if len(S)==len(r['four'])]
        if m==20:
            assert len(shortest)==1 and len(set(shortest[0])|{k+1 for k in shortest[0]})==18
        if m<=18:
            cnt=sum(not full5(m,tuple(sorted({0,m}|{i+(2*i<=M) for i in S}))) for S in shortest)
            assert cnt==int(m==18)
        print(m,'quartic / fifth / min count / valid',len(r['four']),cost,r['nopt'],len(T))
    print('quintic supports',N,'independent quartic comparison',N4)
def examples():
    S=(0,1,2,3,4,5,8,10,11,12,13,14)
    assert full4(13,S[:-1]) and not full5(14,S)
    assert direct(14,(0,2,3,5,8),1,Q(1,4))==Q(-105,64)
    G=(0,1,2,3,4,7,10,13,14,15,16,17)
    assert full4(17,G) and len(G)==12
    W=tuple(sorted({0,18}|{k+(2*k<=17) for k in G}))
    assert not full5(18,W)
    assert direct(18,(5,8,10,13,18),-1,Q(1,2))==-18
    print('one-sided failure m=14 and centre compression failure m=18 PASS')

def relabel(A,a,b,m):
    return [(b-a)**l*sum(A[j]*comb(j,l)*a**(j-l)*m**(5-j) for j in range(l,6)) for l in range(6)]
def mtransform(a,b,m):
    # homogeneous substitution x=(a+b*t)/(m*(1+t))
    return [[m**(5-j)*sum(comb(j,r)*comb(5-j,i-r)*a**(j-r)*b**r
          for r in range(max(0,i-5+j),min(i,j)+1)) for j in range(6)] for i in range(6)]
def val(m,R,s,x):return sum(t*x**i for i,t in enumerate(directpower(m,R,s)))
def finite():
    from Design64 import lower4
    D=json.loads((home/'finite.json').read_bytes());total=0;hard=0
    assert sorted(map(int,D))==[*range(23,70),100,128,256,512,1000,4096,10000,100000]
    for key,G in D.items():
        m=int(key);assert G==sorted(set(G)) and G[0]==0 and G[-1]==m
        w=6 if m<=69 else 5;count=0
        for i,(a,b) in enumerate(zip(G,G[1:])):
            j=min(max(0,i-w+1),len(G)-2*w)
            S=sorted(set([0,m]+G[j:j+2*w]));assert G[i] in S and G[i+1] in S
            C=mtransform(a,b,m)
            for R,s in roots5(S):
                A=directpower(m,R,s)
                if any(sum(r*y for r,y in zip(t,A))<0 for t in C):
                    hard+=1;assert nonneg(relabel(A,a,b,m))
                count+=1
        total+=count
        M=m-1;Z=lower4(M,True)
        assert Z[0]==3 and Z[-1]==M-3
        for l,r in zip(Z,Z[1:]):
            valid=lambda t:M*(t-l)**2<=3*(l+t)*(2*M-t-l)+6*M
            assert valid(r) and (r==M-3 or not valid(r+1))
        if m>69:print('M+1 / lower / read / tests',m,lower4(M)+1,len(G),count)
    print('finite direct fifth-order intervals',total,'second pass',hard)
    S=D['4096'];i=S.index(3539)
    Z=S[i-4:i+6];R=(3386,3502,3539,3574,3608)
    assert len(Z)==10 and all(prod(t-k for k in R)>=0 for t in Z)
    assert val(4096,R,1,Q(3539,4096))==Q(-11883026446387121399,35184372088832)
    assert any(prod(t-k for k in R)<0 for t in S)
    N=100000;S=set(D[str(N)]);assert len(S)==600 and 99940 in S
    G=S-{99940}; R=(N,99934,99946,99956,99965)
    assert {t for t in S if -prod(t-k for k in R)<0}=={99940}
    assert val(N,R,-1,Q(1999,2000))==Q(-23262810341497,40000000000)
    print('local gap at 4096 and 599 -> 600 strict extension PASS')
if __name__=='__main__':small();examples();finite()
