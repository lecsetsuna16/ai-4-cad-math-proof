"""Generate exact small-layer tests. No LP. Root lists are signed integer polynomials."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb,prod
from functools import lru_cache
from pathlib import Path
import json
def power(m,R,sgn=1):
    # Multiply falling factorials by (T-k) before taking the binomial expectation.
    A=[sgn]+[0]*len(R)
    for k in R:A=[(i-k)*a+(m-i+1)*A[i-1] if i else -k*a for i,a in enumerate(A)]
    return A
def layer(m,S):
    I=list(zip(S,S[1:]))
    for r,(a,b) in enumerate(I):
        for c,d in I[r+2:]:yield (a,b,c,d),1
        if r and b<S[-1]:yield (S[0],a,b,S[-1]),-1
def tobern(A,u,v,den):
    # degree 4 on [u/den,v/den], scaled by 12 den^4
    t=[(v-u)**j*sum(A[i]*comb(i,j)*u**(i-j)*den**(4-i) for i in range(j,5)) for j in range(5)]
    return [sum(t[k]*comb(h,k)*(12//comb(4,k)) for k in range(h+1)) for h in range(5)]
def locate(B,a=0,den=1):
    if min(B)>=0:return
    if B[0]<0:return Q(a,den)
    if B[-1]<0:return Q(a+1,den)
    assert den<1<<22,('unresolved',B)
    L=[sum(comb(j,t)*B[t] for t in range(j+1))<<(4-j) for j in range(5)]
    R=[sum(comb(4-j,t)*B[j+t] for t in range(5-j))<<j for j in range(5)]
    if L[-1]<0:return Q(2*a+1,den*2)
    y=locate(L,a*2,den*2)
    return y if y is not None else locate(R,a*2+1,den*2)
@lru_cache(None)
def fail(m,R,s):
    A=power(m,R,s)
    try:return locate(tobern(A,0,1,1))
    except AssertionError:
        # Exact split at a non-dyadic rational contact. Do not convert a cap to a verdict.
        for d in range(3,85):
            for k in range(1,d):
                if sum(v*k**j*d**(4-j) for j,v in enumerate(A)):continue
                L=tobern(A,0,k,d);T=tobern(A,k,d,d)
                if min(L+T)>=0:
                    print('rational contact',m,R,s,k,d,A)
                    return None
        raise
def design(m):
    mandatory=sorted(set(range(4))|set(range(m-3,m+1)))
    optional=[i for i in range(m+1) if i not in mandatory]
    cuts={};best=None;count=good=0
    for b in range(len(optional)+1):
        for extra in combinations(optional,b):
            S=tuple(sorted(mandatory+list(extra)))
            mask=sum(1<<i for i in S)
            if any(not(mask&X) for X in cuts):continue
            for R,s in layer(m,S):
                x=fail(m,R,s)
                if x is None:continue
                X=sum(1<<i for i in range(m+1) if s*prod(i-r for r in R)<0)
                assert X and not(X&mask)
                cuts[X]=[R,s,str(x)]
                break
            else:
                good+=1
                if best is None:best=S
                if len(S)==len(best):count+=1
    return dict(m=m,opt=best,nopt=count,valid=good,cuts=list(cuts.values()))
if __name__=='__main__':
    sets=[]
    for m in range(4,21):
        obj=design(m);sets.append(obj)
        print(m,len(obj['opt']),obj['nopt'],obj['valid'],len(obj['cuts']),obj['opt'],flush=True)
    Path(__file__).with_name('small.json').write_text(json.dumps(sets,separators=(',',':')),encoding='ascii')
