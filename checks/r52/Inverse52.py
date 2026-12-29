"""Exact row tests for a fixed basis convention. scipy only used to propose, never to accept."""
from math import comb
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from time import perf_counter
import json,sys
def choose(n,t):
    if t<0:return 0
    if n<0:return (-1)**t*comb(t-n-1,t)
    return comb(n,t) if t<=n else 0
def tables(p,q):
    n=p+q;N=comb(n,p)
    src=list(product(range(p+1),range(q+1)))
    tri=[(i,j) for i in range(n+1) for j in range(n+1-i)]
    K=[[choose(i,a)*choose(j,b)*choose(n-i-j,p-a-j+b) for a,b in src] for i,j in tri]
    assert all(sum(t)==N for t in K)
    return N,src,tri,K+[t[::-1] for t in K]
def one(p,q):
    n=p+q;N,src,tri,K=tables(p,q)
    # Coefficient extraction of (1+s)^p (1+r)^q X(r/(1+s),s/(1+r)) = Y(r,s).
    R=[]
    for a,b in src:
        w=[]
        for j0,(i,j) in enumerate(tri):
            if i>a or j>b:continue
            z=sum((-1)**l*choose(n-i-j,l)*choose(j-q,a-i-l)*choose(i-p,b-j-l) for l in range(min(a-i,b-j)+1))
            if z:w.append((j0,F(z*comb(n,i)*comb(n-i,j),comb(p,a)*comb(q,b))))
        col=[F(0)]*len(src)
        for k,u in w:
            for j,v in enumerate(K[k]):
                if v:col[j]+=u*v
        assert col[len(R)]==N and sum(map(abs,col))==N
        R.append(w)
    norms=[sum(abs(h) for i,h in a) for a in R]
    return R,max(norms),max(min(i,j) for i,j in zip(norms,norms[::-1]))
def make(p,q):
    import numpy as np
    from scipy.optimize import linprog
    N,S,T,A=tables(p,q)
    M=np.asarray(A,dtype=float)/N
    B=np.linalg.pinv(M)
    scale=1<<32
    stub=[[round(float(h)*scale) for h in r] for r in B]
    Q=10**11
    # solve dual infinity-distance problem for symmetry representatives only
    proj=[];U=[];V=[];T1=[]
    cols=len(S);piv=set()
    for k,(a,b) in enumerate(S):
        rep=min(k,cols-1-k)
        if p==q:rep=min(rep,S.index((b,a)),S.index((p-b,p-a)))
        if rep!=k:continue
        piv.add(k)
        lp=linprog(-np.eye(cols)[k],A_ub=np.r_[M,-M],b_ub=np.ones(2*len(A)),bounds=(None,None),method='highs-ds',options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
        if not lp.success:raise RuntimeError((p,q,k,lp.message))
        u,v=np.split(-lp.ineqlin.marginals,2)
        proj.append((k,round(-lp.fun,7)))
        U.append([k,[[i,round(float(x)*Q)] for i,x in enumerate(u-v) if abs(x)*Q>=.5]])
        V.append([k,[round(float(x)*Q) for x in lp.x]])
    print(p,q,'LP proposals',len(proj),sorted(proj,key=lambda x:-x[1])[:5],flush=True)
    return dict(p=p,q=q,scale=scale,B=stub,Q=Q,U=U,V=V)
def sparse(K):return [[(i,a) for i,a in enumerate(row) if a] for row in K]
def solve(A,b):
    # Bareiss elimination on a square integer system; the last column is the RHS.
    n=len(b);M=[row[:]+[v] for row,v in zip(A,b)];prev=1
    for j in range(n-1):
        i=next(i for i in range(j,n) if M[i][j]);M[i],M[j]=M[j],M[i]
        row=M[j];p=row[j]
        for i in range(j+1,n):
            m=M[i];a=m[j]
            for k in range(j+1,n+1):
                z,r=divmod(p*m[k]-a*row[k],prev)
                assert not r
                m[k]=z
        prev=p
    x=[F(0)]*n
    for i in reversed(range(n)):
        x[i]=(F(M[i][-1])-sum(x[j]*M[i][j] for j in range(i+1,n) if M[i][j]))/M[i][i]
    return x
def exact(d):
    N,S,T,A=tables(d['p'],d['q'])
    k,r=max(d['U'],key=lambda row:sum(abs(h) for j,h in row[1]))
    assert len(r)==len(S)
    M=[A[i] for i,w in r];s=[N if w>0 else -N for i,w in r]
    v=solve(M,s)
    a=solve(list(map(list,zip(*M))),[N*int(j==k) for j in range(len(S))])
    assert max(abs(sum(c*v[j] for j,c in l)) for l in sparse(A))<=N
    assert all(sum(c*t for c,t in zip(a,U) if t)==N*int(j==k) for j,U in enumerate(zip(*M)))
    assert sum(map(abs,a))==v[k]
    return k,v,a
def bounds(d):
    p,q=d['p'],d['q'];N,S,T,A=tables(p,q);n=len(S);D=sparse(A)
    B=d['B'];Q=d['Q'];b=d['scale']
    assert len(B)==n and all(len(r)==len(A) for r in B)
    def defect(k,row,L):
        w=[0]*n;w[k]=-N*L
        for i,c in row:
            for j,t in D[i]:w[j]+=t*c
        return F(sum(map(abs,w)),L*N)
    def dual(v):
        return F(max(map(abs,v))*N,max(abs(sum(c*v[j] for j,c in r)) for r in D))
    rho=max(defect(k,enumerate(r),b) for k,r in enumerate(B))
    r=max(B,key=lambda s:sum(map(abs,s)));assert rho<1
    old=F(sum(map(abs,r)),b)/(1-rho)
    v=[sum((1 if i>0 else -1 if i<0 else 0)*a for i,a in zip(r,t)) for t in B]
    orig=dual(v)
    low=max(dual(v) for k,v in d['V'])
    # Complete symmetry orbits checked by permutation of the actual matrix.
    trans=[list(range(n)),list(reversed(range(n)))]
    if p==q:
        a=[S.index(t[::-1]) for t in S];trans.extend([a,a[::-1]])
    assert all(sorted([[r[j] for j in t] for r in A])==sorted(A) for t in trans)
    assert {t[k] for t in trans for k,r in d['U']}==set(range(n))
    R=max(defect(k,r,Q) for k,r in d['U'])
    ub=F(max(sum(abs(x) for j,x in r) for k,r in d['U']),Q)
    # Rowwise residual repaired by the previous left inverse.
    hi=max(F(sum(abs(x) for j,x in r),Q)+defect(k,r,Q)*old for k,r in d['U'])
    assert orig<=hi and low<=hi<=old and R<1
    _,cond,pick=one(p,q)
    print((p,q),cond,pick,'defect',float(rho),'prior interval',float(orig),float(old),'LP',float(low),float(hi),flush=True)
    k,v,a=exact(d)
    other=max(F(sum(abs(x) for j,x in r),Q)+defect(i,r,Q)*old for i,r in d['U'] if i!=k)
    assert other<v[k] and low<=v[k]<=hi
    print('exact max row',S[k],v[k],float(v[k]),'others below',float(other))
    return dict(p=p,q=q,source=n,both=len(A),single=cond,choose=pick,rho=rho,lo0=orig,hi0=old,rhoLP=R,low=low,high=hi,
         index=k,worst=S[k],opt=v[k],other=other,dual=v,decoder=[[j,x] for (j,_),x in zip(dict(d['U'])[k],a)])
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    path=Path(__file__).resolve().parent/'input'/'Proposed52.json'
    if len(sys.argv)>1:
        assert sys.argv[1]=='propose' and not path.exists()
        vals=[make(p,q) for p,q in [(3,3),(7,5),(10,10)]]
        path.write_text(json.dumps(vals,separators=(',',':')),encoding='ascii')
    vals=json.loads(path.read_bytes())
    for v in vals:bounds(v)
