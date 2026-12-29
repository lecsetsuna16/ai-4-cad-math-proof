"""Independent finite checks of D(p,q) and the one-linear-direction formula.
Standard library only. Fixed complete triangles in the R52/R53 orientation.
"""
from math import comb
from fractions import Fraction as Q
if not __debug__: raise RuntimeError('enable assertions')
def choose(m,l):
    return comb(m,l) if 0<=l<=m else 0
def grid(p,q):
    n=p+q
    points={}
    cols=[(a,b) for a in range(p+1) for b in range(q+1)]
    for i in range(n+1):
        for j in range(n+1-i):
            D=comb(n,i)*comb(n-i,j)
            r=[Q(choose(p,a)*choose(q,b)*choose(p-a,j-b)*choose(q-b,i-a),D) for a,b in cols]
            assert sum(r)==1 and min(r)>=0
            for I,J,v in ((i,j,r),(n-i,n-j,r[::-1])):
                if (I,J) in points: assert points[I,J]==v
                assert sum(t*a for t,(a,b) in zip(v,cols))*n==p*I
                assert sum(t*b for t,(a,b) in zip(v,cols))*n==q*J
                points[I,J]=v
    assert len(points)==len(set(tuple(x) for x in points.values()))==(n+1)**2
    return points
def test(q):
    n=q+1
    G=grid(1,q)
    r=n//2
    rownorm=[]
    chosen=set()
    for i in [0,n]:
        for j in range(n):
            left=sum(comb(n,k) for k in range(j+1))
            right=2**n-left
            kset=range(j+1) if j<r else range(j+1,n+1)
            z={k:Q((-1)**abs(j-k+int(j>=r))*comb(n,k),comb(q,j)) for k in kset}
            assert sum(abs(v) for v in z.values())==Q(min(left,right),comb(q,j))
            rownorm.append(sum(abs(v) for v in z.values()))
            chosen.update((i,k) for k in z)
            for u in range(2*n):
                assert sum(w*G[i,k][u] for k,w in z.items())==int(u==i+j)
    assert len(chosen)==2*n and not any(b==r for a,b in chosen)
    j=rownorm.index(max(rownorm))
    L=sum(comb(n,k) for k in range(j+1))
    R=2**n-L
    y=[(-1)**k*(min(Q(1),Q(R,L)) if k<=j else -min(Q(1),Q(L,R))) for k in range(n+1)]
    assert max(map(abs,y))==1 and sum((-1)**k*comb(n,k)*s for k,s in enumerate(y))==0
    x=[sum((-1)**(j-k)*comb(n,k)*y[k] for k in range(j+1))/comb(q,j) for j in range(n)]
    assert max(map(abs,x))==max(rownorm)
    for (i,j),v in G.items():
        assert sum(a*b for a,b in zip(x+x,v))==y[j]
    return len(G),len(chosen),str(max(rownorm))
for p,q in [(2,2),(2,3),(3,3),(4,6),(7,5),(10,10)]:
    print('grid',p,q,len(grid(p,q)))
for q in range(1,17):
    print('degrees 1,',q,'unique / necessary and sufficient / amplification',*test(q))
print('PASS')
