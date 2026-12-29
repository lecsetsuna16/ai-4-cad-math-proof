"""Rank-sized recovery via transverse coefficient extraction and repeated univariate inversion."""
from Core58 import *
def inverse(A):
    n=len(A)
    B=[list(r)+[Q(i==j) for i in range(n)] for j,r in enumerate(A)]
    for j in range(n):
        t=B[j][j];assert t
        B[j]=[x/t for x in B[j]]
        for i in range(n):
            if j!=i:B[i]=[x-B[i][j]*y for x,y in zip(B[i],B[j])]
    return [b[n:] for b in B]
def plan(p,q):
    n=p+q
    edges={j:[i*(n-j)//p for i in range(p+1)] for j in range(q//2+1)}
    A={j:inverse([[Q(choose(i,k),comb(n,k)) for k in range(p+1)] for i in ids]) for j,ids in edges.items()}
    H=(n+1)*(n+2)//2
    def index(i,j):return (n+1)*i-i*(i-1)//2+j
    def row(a,b):
        back=b>q//2
        if back:a,b=p-a,q-b
        Z={}
        for j in range(b+1):
            def lift(l):
                r=p-l
                if r==0:return int(j==b)
                return (-1)**(b-j)*Q(comb(r+b-j-1,b-j)*comb(n-l,j),comb(q,b))
            T=[Q(choose(a,k),comb(p,k))*lift(k) for k in range(p+1)]
            for i,col in zip(edges[j],zip(*A[j])):
                v=dot(T,col)
                if v:Z[index(i,j)+back*H]=v
        return Z
    return [row(a,b) for a in range(p+1) for b in range(q+1)]
def lower(p,q):
    # Compactly supported alternating modulation, no square roots in the stored witness.
    n=p+q;k=q//2;R=math.isqrt(q)
    A=[(-1)**j*max(0,R*R-(j-k)**2)**p for j in range(q+1)]
    X=max(Q(abs(a),comb(q,j)) for j,a in enumerate(A))
    Y=max(Q(abs(sum(comb(p,h)*A[j-h] for h in range(p+1) if 0<=j-h<=q)),comb(n,j)) for j in range(n+1))
    return X/Y
def cost(p,q):
    L=plan(p,q)
    return dict(p=p,q=q,d=len(L),used=len(set().union(*(set(t) for t in L))),
                norm=max(sum(abs(x) for x in z.values()) for z in L),lower=lower(p,q))
if __name__=='__main__':
    rows=[cost(p,q) for p in [2,3,4] for q in [4,8,16,32,64]]
    (root/'scales.json').write_text(json.dumps(rows,default=str),encoding='ascii')
    for r in rows:print(r['p'],r['q'],r['used'],float(r['norm']),float(r['lower']))
