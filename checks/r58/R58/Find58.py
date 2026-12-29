"""Discovery. Floating bases are proposals. Only the exact independent replay can sign."""
from Core58 import *
import numpy as np
if (root.parent.parent/'work'/'scipy20').is_dir():sys.path.append(str(root.parent.parent/'work'/'scipy20'))
from scipy.optimize import linprog
from itertools import product
def basic(A,b,n):
    M=[list(map(Q,v))+[Q(a)] for v,a in zip(A,b)]
    # Sparse RREF of small consistent systems, allowing free unknowns.
    k=0;leads=[]
    for j in range(n):
        z=next((i for i in range(k,len(M)) if M[i][j]),None)
        if z is None:continue
        M[k],M[z]=M[z],M[k]
        M[k]=[a/M[k][j] for a in M[k]]
        for i in range(len(M)):
            if i!=k and M[i][j]:M[i]=[a-M[i][j]*t for a,t in zip(M[i],M[k])]
        leads.append(j);k+=1
    assert all(r[-1]==0 for r in M[k:])
    out=[Q(0)]*n
    for j,r in zip(leads,M):out[j]=r[-1]
    return out
def search(p,q,numer,denom,tight=1,cap=28):
    h,D=design(p,q);ids=sorted(D);m=len(ids);n=len(D[ids[0]])
    X=np.array(list(D.values()),float)/h;assert ids==list(D)
    E=np.eye(n);J=np.vstack((X,-X));b=np.ones(2*m)
    idx={i:k for k,i in enumerate(ids)}
    def lp(S,j,box=False):
        a=[idx[i] for i in S];T=np.array(a+[i+m for i in a],int)
        Z=linprog(-E[j],A_ub=J[T],b_ub=b[T],bounds=(-10000,10000) if box else (None,None),method='highs-ds')
        assert Z.success
        return Z
    def primal(Z,S,j):
        k=len(S);z=Z.ineqlin.marginals
        R=[i for t,i in enumerate(S) if abs(z[t]-z[t+k])>1e-8]
        Y=basic(zip(*(D[i] for i in R)),[h*(i==j) for i in range(n)],len(R))
        return sum(map(abs,Y)),list(zip(R,Y))
    A=[lp(ids,i) for i in range(n)]
    Z=[primal(a,ids,i)[0] for i,a in enumerate(A)]
    C=max(Z);k=Z.index(C)
    T=A[k].x;G=[i for i in D if abs(dot(T,D[i]))>h-1e-7]
    v=basic([D[i] for i in G],[h if dot(T,D[i])>0 else -h for i in G],n)
    assert v[k]==C and max(abs(dot(v,r)) for r in D.values())==h
    print('p,q',p,q,'C',C,'critical',[(i,len(primal(A[i],ids,i)[1])) for i,z in enumerate(Z) if z==C],flush=True)
    old=C;C=Q(numer,denom);assert old<=C
    groups={};K=set()
    def cut(Z,j):
        S=Z.x
        # Exact reconstruction of exposed violation sets using integer Fourier-free tests.
        for denom in (10**7,10**10,10**12):
            u=list(map(int,np.rint(S*denom)))
            g=frozenset(i for i in D if abs(dot(D[i],u))*C.numerator>=h*C.denominator*u[j])
            if g and not g&K and u[j]>0:
                groups[g]=(j,u)
                return
        raise ArithmeticError
    table=set(t for i,a in enumerate(A) for t,x in primal(a,ids,i)[1] if x)
    forced=set()
    for i in sorted(table):
        K=set(ids)-{i}
        # remove one row and only test decoders that used it
        for j,a in enumerate(A):
            w=a.ineqlin.marginals
            if abs(w[idx[i]]-w[m+idx[i]])<1e-8:continue
            res=lp(sorted(K),j,True)
            if -res.fun>float(C)+1e-7:
                cut(res,j);forced.add(i);break
    print('forced',len(forced),'rank',n,flush=True)
    for it in range(cap):
        gs=reduce_groups(groups)
        H=[x for x in gs if len(x)>1]
        chosen,calls=hit(H)
        assert forced<=set(ids)
        L=sorted(forced|set(chosen));K=set(L)
        if it%10==0:print(it,'lb',len(K),'active',len(H),'nodes',calls,flush=True)
        ok=True
        for j in range(n):
            z=lp(L,j,True)
            if -z.fun>float(C)+1e-7:
                if tight:
                    T=set(L)
                    for i in sorted(set(ids)-T,key=lambda a:abs(dot(D[a],z.x))):
                        if abs(dot(D[i],z.x))<h-1e-6:
                            T.add(i);continue
                        alt=lp(sorted(T|{i}),j,True)
                        if -alt.fun>float(C)+1e-7:T.add(i);z=alt
                    cut(z,j);ok=False
                    if len(groups)>10 and it>1:break
                else:cut(z,j);ok=False
        if ok:
            sol=[primal(lp(L,j),L,j) for j in range(n)]
            assert max(x for x,y in sol)<=C
            d=dict(degrees=[p,q],old_opt=old,budget=C,selection=L,dual=v,decoder=[r for x,r in sol],
                forced=[[i,*groups[frozenset([i])]] for i in sorted(forced)],
                groups=[[sorted(g),*groups[g]] for g in H],iterations=it+1)
            f=root/('fixed-%d-%d-%d-%d.json'%(p,q,numer,denom))
            f.write_text(json.dumps(d,default=str,separators=(',',':')),encoding='ascii')
            audit(p,q,json.loads(f.read_bytes()))
            return
    print('UNRESOLVED',p,q,len(K))
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    for arg in sys.argv[1:]:search(*map(int,arg.split(',')))
