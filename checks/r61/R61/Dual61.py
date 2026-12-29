"""Construct explicit legal opposite-source directions for a disjoint family of required rows.
No optimizer. All locations exact. Provides an independent check on the layer argument.
"""
from Layers61 import *
from math import comb
def c(n,k):return comb(n,k) if 0<=k<=n else 0
def mono(q,i,j,a,b):
    # Mixed moment by counting disjoint, uniformly sampled slots.
    n=q+2;s=max(0,i+j-n)
    return F(sum(c(s,r)*c(i-s,a-r)*c(j-r,b) for r in range(a+1)),c(n,a)*c(n-a,b))
def construct(q):
    n=q+2
    for j in range(n+1):
        r=min(j,n-j)
        if r>=q:continue
        # Univariate reflected endpoint marker.
        yield True,0,j>n-j,[(r,-1),(r+1,n-r)],F(1,2*(n-r))
    # row i=1 at j=n-2. conditional remaining y-count is n-1, reverse it.
    yield True,1,True,[(1,-1),(2,n-2)],F(1,2*(n-2))
    for m in range(3,n+1):
        H=greedy(m)
        for k,a in zip(H,H[1:-1]):
            l=a+1
            if a==m-1:k=a-1
            assert slack(m,k,l)<0
            # g(x*) strictly negative and all retained quadratic coefficients nonnegative.
            yield False,n-m,False,[(0,k*l),(1,m*(1-k-l)),(2,m*(m-1))],F(k+l-1,2*(m-1))
@lru_cache(None)
def block(q,a,b):
    return [mono(q,i,j,a,b) for i,j in product(range(q+3),repeat=2)]
def proof(q,s,j,reverse,G,t):
    n=q+2;deg=q if s else 2
    if reverse:G=[(r,(-1)**r*sum(w*comb(d,r) for d,w in G if d>=r)) for r in range(deg+1)];t=1-t
    g=sum(w*t**d for d,w in G)
    assert g<0 and 0<t<1
    def powers(b):
        return [(j,d,w) if s else (d,j,w) for d,w in b]
    terms=powers(G)
    a,b=(j+1,0) if s else (0,j+1)
    T=block(q,a,b);B=[sum(w*h for h,(_,_,w) in zip(col,terms)) for col in zip(*(block(q,u,v) for u,v,w in terms))]
    M=max([F(0)]+[-z/r for z,r in zip(B,T) if r])
    terms.append((a,b,M));J=[v+w*M for v,w in zip(B,T)]
    eta=min(F(1,2),-g/(2*(M+1)))
    x,y=(eta,t) if s else (t,eta)
    C=[sum(w*F(c(i,a)*c(j0,b),c(2,a)*c(q,b)) for a,b,w in terms) for i,j0 in product(range(3),range(q+1))]
    h=max(1,max(J))
    v=[1-2*p/h for p in C]
    return x,y,v,[k for k,a in enumerate(J) if a<0]
def generate(q):
    W=[]
    for r in construct(q):
        a,b,v,L=proof(q,*r)
        W.extend([(a,b,v,L),(1-a,1-b,v[::-1],[(q+3)**2-1-i for i in L])])
    if q==2:
        for i,j,m,v in json.loads((root/'cuts2.json').read_bytes())['cuts']:
            w=[F(t,10**10) for t in v]
            W.append((F(i,m),F(j,m),w,[2,10] if i<m/2 else [14,22]))
    return W
if __name__=='__main__':
    for q in range(2,8):
        D=generate(q)
        print(q,len(D))
        (root/f'dual{q}.json').write_text(json.dumps(D,default=str,separators=(',',':')),encoding='ascii')
