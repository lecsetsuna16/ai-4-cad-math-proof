"""Independent de Boor, collocation, and coefficient proofs. No imports from generators."""
from fractions import Fraction as F
from math import lcm
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
if not __debug__:raise RuntimeError
def read(n):return json.loads(Path(n+'42.json').read_bytes())
def inside(p):
    return all(0<=z<=1 for z in p)and min(sum((x-F(i,4))**2 for x in p)for i in [1,3])>=F(1,256)
def points(X,b):return [tuple(F(x,2**b)for x in t)for t in X]
@lru_cache(None)
def line(x,k):
    K=[F(0)]*3+[F(1,2)]*k+[F(1)]*3
    s=next(i for i in range(2,len(K)-3)if K[i]<K[i+1]and K[i]<=x<=K[i+1])
    R={s:F(1)}
    for r in (1,2):
        Z={}
        for i,t in R.items():
            a=t*(x-K[i])/(K[i+r]-K[i])
            Z[i]=Z.get(i,0)+a;Z[i-1]=Z.get(i-1,0)+t-a
        R=Z
    v=[R.get(i,F(0)) for i in range(3+k)];assert min(v)>=0 and sum(v)==1
    return v
def w(k):
    z=[F(0)]*3+[F(1,2)]*k+[F(1)]*3;g=[(z[i]+z[i+1])/2 for i in range(1,len(z)-2)]
    return [1+a*b/4 for a,b in product(g,repeat=2)]
@lru_cache(None)
def shape(k,p):
    x,y=p;l=[a*b for a,b in product(line(x,k),line(y,k))]
    return l
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def evalH(H,k,p):return [dot(shape(k,p),c)for c in zip(*H)]
def diff(H,J):return [1000*(t[2]-u[2])for t,u in zip(H,J,strict=True)]
def calc(a,k,p):
    h=shape(k,p);return dot(a,h)/dot(h,w(k))
def rows(A,k):
    return [[x/dot(shape(k,p),w(k))for x in shape(k,p)]for p in A]
def solve(M):
    n=len(M);V=[a+[int(i==j)for j in range(n)]for i,a in enumerate(M)]
    for j in reversed(range(n)):
        t=max(range(j+1),key=lambda i:abs(V[i][j]));assert V[t][j]
        V[t],V[j]=V[j],V[t];x=V[j][j]
        V[j]=[u/x for u in V[j]]
        for i in range(n):
            if i!=j and V[i][j]:V[i]=[b-a*V[i][j]for b,a in zip(V[i],V[j])]
    return [a[n:]for a in V]
# Produce exact Bernstein matrices by evaluating at knots/midpoints, then subdivide.
def combine(V,t):
    return tuple(sum(a*b for a,b in zip(v,t)if b)for v in zip(*V))
def convert(V):
    return [[l,tuple(2*x-(a+b)/2 for x,a,b in zip(m,l,h)),h]for l,m,h in V]
def blocks(k,M):
    n=1+int(k>0)
    for a,b in product(range(n),repeat=2):
        P=[[combine(M,shape(k,(F(2*a+i,2*n),F(2*b+j,2*n)))) for j in range(3)]for i in range(3)]
        A=list(zip(*convert(list(zip(*convert(P))))))
        H=lcm(*(x.denominator for l in A for v in l for x in v))
        yield [[tuple(int(x*H)for x in v)for v in l]for l in A]
def adj(a,b):
    return tuple(2*(x+y)for x,y in zip(a,b))
def split(M):
    Z=[tuple(x+2*y+z for x,y,z in zip(a,b,c))for a,b,c in M]
    return [list(zip(*[[tuple(4*x for x in r[t]),adj(r[t],r[1]),z][::e]for r,z in zip(M,Z)]))for t,e in [(0,1),(2,-1)]]
def walk(A,n,i=0,j=0):
    if n==1:
        for u,v in product(range(3),repeat=2):yield (i+u,j+v),A[u][v]
    else:
        for b,U in enumerate(split(A)):
            for a,T in enumerate(split(U)):yield from walk(T,n//2,i+a*n,j+b*n)
def cert(A,k,n=16):
    assert len(A)==len(set(A))==(3+k)**2 and all(inside(p)for p in A)
    V=solve(rows(A,k));M=[r+[d] for r,d in zip(V,w(k))]
    Y={}
    for z,T in enumerate(blocks(k,M)):
        for (i,j),v in walk(T,n):
            assert v[-1]>0 and sum(v[:-1])==v[-1]
            Y[z,i,j]=F(sum(map(abs,v[:-1])),v[-1])
    return Y
def audit():
    plans=read('Plan')
    for plan in plans:
        for op in plan['choices']:
            C=cert(points(op['sites'],plan['b']),plan['k'])
            assert max(C.values())==F(op['C'])
            for z,(v,pt)in enumerate(op['blocks']):assert C[(z,*pt)]==F(v)
    G=[p for p in product([F(i,4)for i in range(5)], repeat=2)if inside(p)]
    d=read('Dual');C=d['C'];t={}
    for j,B in enumerate(d['bases']):
        L=cert([G[a]for a in B],1,d['N'])
        for p in sorted(L):t[p]=min(t.get(p,L[p]),L[p])
    assert max(t.values())<=F(C)
    print('independent rational operator bounds; 23-row certificate',C)
    T=read('Nets');samples=read('Replay');Z=T['collision']
    for y in T['cases']:
        k=y['k'];J=[[F(z)for z in p]for p in y['reference']]
        V=points(y['sites'],y['b']);x=next(t for t in plans if t['k']==k and t['b']==y['b'])
        assert all(P['sites']==y['sites'] and F(P['C'])<F(5,2)for P in x['choices']if P['tag']==x['best'])
        assert [r[-1]for r in J]==w(k)
        assert list(map(F,y['knots']))==[0]*3+[F(1,2)]*k+[1]*3
        for p in product([F(i,4)for i in range(5)],repeat=2):
            a,b=p;u,v,h,l=evalH(J,k,p)
            assert l==1+a*b/4 and u==4*a*l and v==2*b*l and h==F(2,25)*a*b*l
        def sheet(W):
            H=[[F(z)for z in p]for p in W]
            assert all(a[:2]+a[3:]==b[:2]+b[3:]for a,b in zip(J,H,strict=True))
            B=diff(H,J)
            for T0 in blocks(k,list(zip(B,w(k)))):
                for _,(a,d0) in walk(T0,4):assert 3*d0<=a<=6*d0
            return B
        f=sheet(y['bad'])
        assert [calc(f,k,p)for p in V]==[F(9,2)+(i==y['omit'])*F(21,20)for i in range(len(V))]
        if k==1:
            low,high=[sheet(Z[l])for l in ('small','large')]
            for W in blocks(1,list(zip(low,w(1)))):
                assert all(2*a<=9*d0 for _,(a,d0)in walk(W,8))
            for p,g in zip(G,Z['codes'],strict=True):
                for B in (low,high):
                    v=5*calc(B,1,p)-g;assert abs(v)<1 or (abs(v)==1 and g%2==0)
            pos=tuple(map(F,Z['site']));assert inside(pos)
            cut=calc(high,k,pos);assert cut>=F(11,2)
            print('collision, 23 replies verified. Bad at',pos,'=',cut,'um')
        for tr in y['truth']:
            B=sheet(tr['net']);peak=F(tr['source_max']);c=tr['codes']
            assert [round(5*(calc(B,k,p)+F(tr['noise'])))for p in V]==c
            # Global maximum attained at (3/8,5/8). Check exact polynomial identity.
            for i,j in product(range(5),repeat=2):
                x0=F(i,4);y0=F(j,4);a=max(0,x0-F(1,2));b=max(0,y0-F(1,2))
                d=(x0-F(3,8))**2+(y0-F(5,8))**2
                if k:d+=a*a*(1+b*b)+max(0,F(1,2)-y0)**2
                if k==2:d+=a*b/2
                assert calc(B,k,(x0,y0))==peak-d/(2*(1+x0*y0/4))
            v=next(x['result'] for x in samples if x['k']==k and x['codes']==c)
            if peak>5:assert v['decision']=='reject' and inside(tuple(map(F,v['test_location'])))
            else:assert v['decision']=='pass'
            # Independent signed proof over all cells, using only the returned words.
            coeff=[dot(r,[g/5-5 for g in map(F,c)])for r in solve(rows(V,k))]
            if peak>5:assert calc(coeff,k,tuple(map(F,v['test_location'])))>0
            else:
                for T0 in blocks(k,[(u,)for u in coeff]):
                    assert all(n<=0 for _,(n,)in walk(T0,4))
        print('degrees (2,2), internal multiplicity',k,'shared net, replay and omission OK')
if __name__=='__main__':audit()
