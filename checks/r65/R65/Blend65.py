"""Rational split certificate, (6,6). Adapted from R64. SciPy proposes a support, not a verdict."""
from math import comb
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
root=Path(__file__).resolve().parent
def tables(q):
    assert q==6
    return [sorted(13*i+j for i,j in product(range(13),repeat=2)
            if not (i+j==12 and i*j or (i in (0,12) and j==6) or (j in (0,12) and i==6)))]
from functools import lru_cache
from itertools import combinations
import sys
if (root.parent.parent/'work'/'scipy20').is_dir():sys.path.append(str(root.parent.parent/'work'/'scipy20'))
import numpy as np
from scipy.optimize import linprog
def c(n,k):return comb(n,k) if 0<=k<=n else 0
def matrix(q):
    n=6+q
    def row(i,j):
        if i+j>n:return row(n-i,n-j)[::-1]
        return [c(i,a)*c(j,b)*c(n-i-j,6-a-j+b) for a,b in product(range(7),range(q+1))]
    return [row(i,j) for i,j in product(range(n+1),repeat=2)]
def gauss(A,b):
    from math import gcd,lcm
    d=lcm(*(Q(x).denominator for x in b))
    M=[list(r)+[int(z*d)] for r,z in zip(zip(*A),b)];n=len(A)
    for j in range(n):
        k=next(k for k in range(j,len(M)) if M[k][j])
        M[k],M[j]=M[j],M[k]
        a=M[j];p=a[j]
        for i in range(j+1,len(M)):
            v=M[i];r=v[j]
            if r:
                z=[p*t-r*w for t,w in zip(v,a)];g=gcd(*z) or 1
                M[i]=[t//g for t in z]
    assert all(r[-1]==0 for r in M[n:])
    w=[0]*n
    for j in reversed(range(n)):
        w[j]=(Q(M[j][-1],d)-sum(t*v for t,v in zip(M[j][j+1:n],w[j+1:]) if t))/M[j][j]
    return w
def merge(Z,a,b,r=Q(1,2)):
    Y={}
    for k,row in Z.items():
        if not k[a]:Y[k]=row;continue
        bits=[]
        for j in range(k[a]+1):
            v=list(k);v[b]+=j;v[a]-=j
            bits.append(Z[tuple(v)])
        Y[k]=tuple(sum(comb(k[a],j)*x*r**j*(1-r)**(k[a]-j) for j,x in enumerate(col)) for col in zip(*bits))
    return Y
def make(q,S,cap=12,strategy=0,precut=False):
    R=matrix(q);n=q+6;h=comb(n,6)
    assert len(R)==(n+1)**2 and all(sum(t)==h for t in R)
    A=np.array([R[i] for i in S],float).T/h
    lookup={tuple(R[i]):[(i,Q(1))] for i in S}
    @lru_cache(None)
    def mix(x):
        if x in lookup:return lookup[x]
        y=np.array(x,float)/h
        M=A/np.where(y>0,y,1.e-12)[:,None]
        F=np.maximum(M.max(axis=0),1.)
        a=linprog(1/F,A_eq=M/F,b_eq=np.sign(y),
                    bounds=(0,None),method='highs-ds',options=dict(primal_feasibility_tolerance=1e-9))
        if not a.success:return None
        J=[t for t,v in zip(S,a.x) if v>1e-12]
        try:y=gauss([R[i] for i in J],x)
        except (StopIteration,AssertionError):return None
        return list(zip(J,y)) if min(y)>=0 else None
    ct=[0,0]
    def solve(T,Z,d):
        ct[0]+=1
        Y=[]
        for k,x in Z.items():
            r=mix(x)
            if r is not None:Y.append(r);continue
            if d==cap or ct[0]>(120 if precut else 160):
                print('cap',T,k,d,ct,flush=True)
                a=linprog(-np.array(x,float),A_ub=A.T,b_ub=np.zeros(len(S)),bounds=(-1,1))
                print(a.fun,a.x.round(4).reshape(7,q+1),flush=True)
                return None
            i,j=max(combinations(range(3),2),key=lambda p:sum((x-y)**2 for x,y in zip(T[p[0]],T[p[1]])))
            if strategy:
                for t,V in enumerate(T):
                    if d>=4 and (V in ((0,1),(1,0)) and k[t]>=1 or (V[0]==Q(1,2) and V[1] in (0,1)) and k[t]>=2):
                        i,j=[m for m in range(3) if m!=t];break
            if d==0 and precut:i,j=0,2
            ratio=Q(1,2)
            if q>=4:
                for t,z in enumerate(T):
                    if z not in ((0,1),(1,0)) or t in (i,j):continue
                    def form(v):return 2*abs(v[0]-z[0])-abs(v[1]-z[1])
                    A0,B0=form(T[i]),form(T[j])
                    if A0*B0<0:ratio=A0/(A0-B0)
            o=[]
            for a,b,r in [(i,j,ratio),(j,i,1-ratio)]:
                V=T[:];V[a]=tuple(x+r*(y-x) for x,y in zip(T[a],T[b]))
                v=solve(V,merge(Z,a,b,r),d+1)
                if v is None:return None
                o.append(v)
            return [i,j,*o] if ratio==Q(1,2) else [i,j,*o,ratio]
        ct[1]+=1
        return dict(weights=Y)
    W=[]
    for b in [0]:
        t=Q(b);T=[(1-t,t),(t,1-t),(t,t)]
        Z={(i,j,n-i-j):tuple(R[(n+1)**2-1-i*(n+1)-j if b else i*(n+1)+j]) for i in range(n+1) for j in range(n-i+1)}
        c=solve(T,Z,0)
        if c is None:return None
        def mirror(t):
            if type(t)==dict:return dict(weights=[[[(n+1)**2-1-k,x] for k,x in row] for row in t['weights']])
            return t[:2]+[mirror(t[2]),mirror(t[3])]+t[4:]
        W.extend([c,mirror(c)])
    print('verified proposal',q,len(S),ct,mix.cache_info(),flush=True)
    return dict(q=q,S=S,trees=W)
if __name__=='__main__':
    for a in sys.argv[1:]:
        q=int(a)
        S=tables(q)[0]
        X=make(q,S,precut=False)
        if X:(root/f'cover{q}.json').write_text(json.dumps(X,default=str,separators=(',',':')),encoding='ascii')
