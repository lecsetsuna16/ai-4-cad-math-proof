"""Direct sum of all shifted homogeneous terms on a fixed diamond chart."""
from atlas import *
def third(d,A,B):
    X0=prod2(A,B);Y0=prod2(minus(ONE,A),minus(ONE,B))
    U,V=tables(X0,d),tables(Y0,d//2)
    return plus(*(times(prod2(U[d-j],V[j]),(-1)**j*comb(d,j)*(O if 2*j<d else O/2))for j in range(d//2+1)))
def blocks(base,T,lines):
    n=sum(base['degree']);z=times(plus(Y,prod2(Y,Y),times(ONE,-1)),O/4)
    U=times(plus(X,times(ONE,O/2),z),O/2)
    V=times(plus(times(ONE,F(3,2)),times(X,-1),z),O/2)
    nodes={(k,i):plus(times(ONE,O/2),times(minus(times(ONE,2*t-1),z),1-2*k)) for k,i,t in lines}
    out=[]
    for a,b in zip(T,T[1:]):
        Xs=sorted({Z,O,*[value(g,0,t)for t in (a,b)for g in nodes.values()]})
        for l,h in zip(Xs,Xs[1:]):
            from functools import lru_cache
            @lru_cache(None)
            def phi(k,i,c,d):
                if not d:assert not i;return ONE
                if i:
                    g=nodes[k,i];p=value(g,Z,a);q=value(g,Z,b)
                    if min(p,q)<=l<h<=max(p,q):
                        s=times(minus(X,times(ONE,q)),O/(p-q))
                        t=times(minus(g,times(ONE,p)),O/(q-p))
                        return times(third(d,s,t),(abs(p-q)/2)**d)
                    if (1-2*k)*(h+l-p-q)<0:return {}
                return tables(minus((U,V)[k],times(ONE,c)),d)[-1]
            G=[{}for _ in range(4)]
            for term in base['terms']:
                i,j=term['index'];u,v=term['origin']
                for k,t in enumerate(term['coeff']):
                    for r,s,w in t:G[k]=plus(G[k],times(prod2(phi(0,i,u,r),phi(1,j,v,s)),w))
            rect=[l,h,a,b];H=grid(G,rect,n,2*n)
            out.append(dict(box=rect,H=H))
    return out
