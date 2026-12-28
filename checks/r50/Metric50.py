"""Reusable spatial information across all 2*8 T records. No task-label input."""
from Trim50 import *
def cproduct(A,C):
    m=3
    P=[[0]*4 for i in range(25)]
    # exact binomial-scale homogeneous product, common degree factors cancel
    for i,a in enumerate(A):
        x,y=divmod(i,3)
        for j,b in enumerate(C):
            u,v=divmod(j,3)
            w=comb(2,x)*comb(2,y)*comb(2,u)*comb(2,v)
            p=P[(x+u)*5+y+v]
            for k in range(3):p[k]+=w*(a[k]*b[3]-b[k]*a[3])
            p[3]+=w*a[3]*b[3]
    return P
def crosscaps(A,C):
    P=cproduct(A,C)
    return [ceilq(1000*sqrtq(max(n2(p[:k])/p[3]**2 for p in P))) for k in (2,3)]
@lru_cache(None)
def tpatch(x):
    g=panel(read('Atlas')['T']['chart'],x)
    return [P for B,P in blocks(g)]
def t_caps():
    out=[]
    for i in range(8):
        mid=tpatch((F(3,8),F(3,8),F(2*i+1,16)))
        A=[tpatch(x) for x in product((F(1,4),F(1,2)),(F(1,4),F(1,2)),(F(i,8),F(i+1,8)))]
        out.append([list(map(max,zip(*(crosscaps(p,z) for p in verts)))) for z,verts in zip(mid,zip(*A))])
    return out
def mix(caps,limit,tight=False):
    g,b,info=limit
    r=[]
    for i,(B,J,R,_) in enumerate(info):
        x,y=[max(row[i][k] for row in caps) for k in (0,1)]
        r.append((B,J,min(R,y) if tight else R,min(x,R)))
    return g,b,r

def refined_caps(level=2):
    # Subdivide the product net for verification only. Positive common factors omitted.
    from math import lcm
    def line(a):
        lo=[];hi=[]
        for k in range(5):
            lo.append(tuple(i<<(4-k) for i in a[0]))
            hi.append(tuple(i<<(4-k) for i in a[-1]))
            a=[add(x,y) for x,y in zip(a,a[1:])]
        return lo,hi[::-1]
    def descend(Z,h):
        if not h:
            yield tuple(max(F(n2(p[:k]),p[3]**2) for p in Z) for k in (2,3));return
        H=[line(Z[i:i+5]) for i in range(0,25,5)]
        for a in (0,1):
            U=[line(v) for v in zip(*(w[a] for w in H))]
            for b in (0,1):yield from descend([x for r in zip(*(u[b] for u in U)) for x in r],h-1)
    def norm(P):
        d=lcm(*(v.denominator for p in P for v in p))
        return [tuple(int(x*d) for x in p) for p in P]
    def coeff(X,Y):
        # restore common Bernstein denominator C(4,i)C(4,j)
        return [scale(144//(comb(4,i//5)*comb(4,i%5)),p)
            for i,p in enumerate(cproduct(norm(X),norm(Y)))]
    A=[[[F(0),F(0)] for j in range(4**level)] for i in range(12)]
    for i in range(8):
        C=tpatch((F(3,8),F(3,8),F(2*i+1,16)))
        for x in product((F(1,4),F(1,2)),(F(1,4),F(1,2)),(F(i,8),F(i+1,8))):
            for j,(P,Q) in enumerate(zip(tpatch(x),C)):
                H=coeff(P,Q)
                if not any(any(a[:3]) for a in H):continue
                for k,(a,b) in enumerate(descend(H,level)):
                    r=A[j][k];r[0]=max(r[0],a);r[1]=max(r[1],b)
    return [[[ceilq(1000*sqrtq(c)) for c in z] for z in B] for B in A]

def regions(B,level):
    if level==0:
        yield B;return
    a,b,c,d=B;t=(a+b)/2;u=(c+d)/2
    for y in ((c,u),(u,d)):
        for x in ((a,t),(t,b)):yield from regions(x+y,level-1)
def finer(cap,lim,level=2):
    G,beta,src=lim
    detail=[]
    for ((B,J,R,_),grid) in zip(src,cap):
        for box,(x,y) in zip(regions(B,level),grid,strict=True):
            detail.append((box,J,min(R,y),min(x,R)))
    return G,beta,detail
