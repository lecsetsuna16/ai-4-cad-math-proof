"""Construct separating polynomials from a deleted cubic gap. No optimizer."""
from Chain62 import *
from functools import lru_cache
import sys
def c(n,k):return comb(n,k) if 0<=k<=n else 0
@lru_cache(None)
def moment(q,a,b):
    n=3+q
    def at(i,j):
        # Distinct slots for the a powers in u and b powers in v.
        t=max(0,i+j-n)
        return Q(sum(c(t,l)*c(i-t,a-l)*c(j-l,b) for l in range(a+1)),c(n,a)*c(n-a,b))
    return [at(i,j) for i,j in product(range(n+1),repeat=2)]
def negative(M,a,b):
    return M*(a+b-1)**2>4*(M-1)*a*b
def badgap(m,k,l):
    M=m-1
    if l<m and negative(M,k,l):return 0
    if k>0 and negative(M,k-1,l-1):return 1
    return None
def intervals(q):
    n=q+3
    # horizontal, layer index, coefficients of g in increasing powers (sparse), witness
    for m in range(4,n+1):
        V=chain(m);M=m-1
        for a,b in zip(V,V[1:-1]):
            k,l=a,b+1
            if badgap(m,b-1,l) is not None:k=b-1
            shift=badgap(m,k,l);assert shift in (0,1)
            u,v=k-shift,l-shift
            g=[u*v,M*(1-u-v),M*(M-1)]
            x=Q(u+v-1,2*(M-1))
            if shift:g=[0]+g
            else:g=[g[0],g[1]-g[0],g[2]-g[1],-g[2]]
            yield False,n-m,dict(enumerate(g)),x
    # vertical edges. The second reversal will give the opposite edge.
    for i,j in [(0,j) for j in range(n+1) if q>3 or j!=3]+[(1,n-2),(1,n-3),(2,n-3)]:
        m=n-i;r=min(j,m-j)
        assert 0<=r<q and j<m or (i==0 and j==n)
        g={r:-1,r+1:m-r};x=Q(1,2*(m-r))
        if r!=j:
            g={l:(-1)**l*sum(a*c(h,l) for h,a in g.items()) for l in range(r+2)}
            x=1-x
        yield True,i,g,x
def make(q):
    n=q+3;D=[]
    for vert,j,g,x in intervals(q):
        y=sum(w*x**l for l,w in g.items())
        assert y<0 and 0<x<1
        U=[(j,l,w) if vert else (l,j,w) for l,w in g.items()]
        z=[sum(a*k for a,(_,_,k) in zip(col,U)) for col in zip(*(moment(q,a,b) for a,b,w in U))]
        a,b=(j+1,0) if vert else (0,j+1)
        base=moment(q,a,b);cap=max([Q(0)]+[-w/v for w,v in zip(z,base) if v])
        U.append((a,b,cap));R=[w+cap*v for w,v in zip(z,base)]
        scale=max(Q(1),max(R));H=[]
        for l,t in product(range(4),range(q+1)):
            h=sum(w*Q(c(l,a)*c(t,b),c(3,a)*c(q,b)) for a,b,w in U)
            H.append(1-2*h/scale)
        eta=min(Q(1,2),-y/(2*(cap+1)))
        X,Y=(eta,x) if vert else (x,eta)
        G=[i for i,r in enumerate(R) if r<0]
        assert G
        D.extend([[X,Y,H,G],[1-X,1-Y,H[::-1],[(n+1)**2-1-i for i in G]]])
    assert len(D)==layer_bounds(q)[0]
    return D
if __name__=='__main__':
    for v in sys.argv[1:]:
        q=int(v)
        W=make(q)
        (root/f'witness{q}.json').write_text(json.dumps(W,default=str,separators=(',',':')),encoding='ascii')
        print(q,len(W),'single',sum(len(g)==1 for x,y,a,g in W))
