"""Independent audit primitives. No source compiler, search or certificate writer imported.
Recover Bernstein coefficients via collocation and inversion, rather than Cox products.
"""
from fractions import Fraction as F
from itertools import product
from math import prod,comb,lcm,isqrt
from functools import lru_cache
import json
from pathlib import Path
def V(x):return tuple(map(F,x))
def vertices(p):
    return product(
        *[tuple(F(int(s or '0',2)+i,1<<len(s)) for i in [0,1]) for s in p])
def factor(k,x):
    return prod(x[j] for j in range(len(x)) if (int(k)>>j)&1)
def pt(M,x):
    return [tuple(sum(z[i][j]*factor(k,x) for k,z in M.items()) for j in range(4)) for i in range(len(M['0']))]
def controls(g):return {k:tuple(map(V,v)) for k,v in g['terms'].items()}
def ratio(s):return tuple(x/s[3] for x in s[:3])
def ref(g):return [(x*w*1000,y*w*1000,z*w*1000,w) for x,y,z,w in map(V,g['ref'])]
@lru_cache(None)
def values(U,p,z):
    # de Boor applied to the unit-vector control polygon
    n=len(U)-p-1
    k=max(i for i in range(n) if U[i]<=z)
    d=[[F(i==j) for j in range(n)] for i in range(k-p,k+1)]
    for r in range(1,p+1):
        for j in range(p,r-1,-1):
            h=k-p+j;a=(z-U[h])/(U[h+p-r+1]-U[h])
            d[j]=[(1-a)*x+a*y for x,y in zip(d[j-1],d[j])]
    assert min(d[-1])>=0 and sum(d[-1])==1
    return [(i,t) for i,t in enumerate(d[-1]) if t]
def eval4(g,P,q,base=False):
    K,d=(g['refKnots'],g['refDeg']) if base else (g['knots'],g['deg'])
    W=len(K[1])-d[1]-1
    I,J=[values(V(u),r,t) for u,r,t in zip(K,d,q)]
    a=[(x*y,P[i*W+j]) for i,x in I for j,y in J]
    return tuple(sum(u*v[k] for u,v in a) for k in range(4))
def deviation(g,x,q):
    a=ratio(eval4(g,pt(controls(g),x),q))
    b=ratio(eval4(g,ref(g),q,True))
    return tuple(u-v for u,v in zip(a,b))
def n2(V):return sum(v*v for v in V)
def box(E,B):
    x,y,r,s=E;a,b,c,d=B
    def f(u,v):return ((u-x)/r)**2+((v-y)/s)**2-1
    lo=f(min(b,max(x,a)),min(d,max(y,c)))
    return lo,max(f(u,v) for u,v in product((a,b),(c,d)))
def topology(g,h):
    t=g['trim'];P=list(map(V,t['ccw']))
    E=list(map(V,t['cw']))
    if h and t['option']:E.append(V(t['option']))
    L=[(y-v,u-x,x*v-u*y) for (x,y),(u,v) in zip(P,P[1:]+P[:1])]
    return E,L
def line_range(w,B):
    a,b,c,d=B;u,v,t=w
    z=[u*x+v*y+t for x,y in product((a,b),(c,d))]
    return min(z),max(z)
def kept(g,h,q):
    E,L=topology(g,h!=0);a,b=q;B=a,a,b,b
    return all(box(e,B)[0]>=0 for e in E) and all(line_range(w,B)[0]>=0 for w in L)
def checkatlas(g,atlas):
    P=g['trim']['ccw'];E,L=topology(g,1)
    assert len(atlas['loops'])==len(E)+1 and atlas['retained_boundary']
    for u,v in map(V,P):
        assert 0<=u<=1 and 0<=v<=1 and kept(g,None,(u,v))
    for i,(x,y,r,s) in enumerate(E):
        for a,b,c in L:
            h=a*x+b*y+c
            assert h>0 and h*h>(a*r)**2+(b*s)**2
        for u,v,p,q in E[:i]:assert abs(x-u)>p+r or abs(y-v)>q+s
    for j,r in enumerate(atlas['loops']):
        uses=r['uses'];assert len(uses)==(4 if j else len(P))
        assert r['orientation']==('cw' if j else 'ccw')
        assert r['exists']==('flag' if r['id']=='Lo' else True)
        for i,t in enumerate(uses):
            n=uses[(i+1)%len(uses)]
            A=list(map(V,t['homogeneous_uv']));B=V(n['homogeneous_uv'][0])
            assert t['end']==n['start'] and all(p[2]>0 for p in A)
            assert all(A[-1][k]*B[2]==B[k]*A[-1][2] for k in range(2))
            if j==0:
                assert A[0][:2]==V(P[i]) and A[0][2]==1
                continue
            assert len(A)==3
            x,y,a,b=E[j-1]
            assert (A[0][0]-x,A[0][1]-y,A[0][2])==[(a,0,1),(0,-b,1),(-a,0,1),(0,b,1)][i]
            # degree-four implicit relation, exact identity via five points
            for t0 in range(5):
                t=F(t0,4)
                u,v,w=(sum(a*b for a,b in zip(z,((1-t)**2,2*t*(1-t),t*t))) for z in zip(*A))
                assert ((u-w*x)/a)**2+((v-w*y)/b)**2==w*w
            assert (A[0][0]-x)*(A[1][1]-y*A[1][2])-(A[0][1]-y)*(A[1][0]-x*A[1][2])<0
@lru_cache(None)
def inverse(n):
    A=[]
    for i in range(n+1):
        z=F(i,n)
        A.append([comb(n,j)*z**j*(1-z)**(n-j) for j in range(n+1)]+[F(i==j) for j in range(n+1)])
    for i in range(n+1):
        b=[x/A[i][i] for x in A[i]]
        for j in range(n+1):
            if j!=i:A[j]=[x-A[j][i]*y for x,y in zip(A[j],b)]
        A[i]=b
    return [v[n+1:] for v in A]
def recover(Z,n):
    return [tuple(sum(a*b for a,b in zip(w,col)) for col in zip(*Z)) for w in inverse(n)]
def recover2(M):
    rows=[recover(a,len(a)-1) for a in M]
    return sum((list(t) for t in zip(*(recover(c,len(M)-1) for c in zip(*rows)))),[])
def interp(g,t,m,n,A,R,shift):
    a,b,c,d=t
    def value(u,v):
        p=eval4(g,A,(u,v))
        r=eval4(g,R,(u,v),True)
        return tuple(x*r[3]-p[3]*(y+s*r[3]) for x,y,s in zip(p,r,shift))+(p[3]*r[3],)
    return recover2([[value(a+i*(b-a)/(m-1),c+j*(d-c)/(n-1)) for j in range(n)] for i in range(m)])
def collocate(g):
    C=controls(g);R=ref(g)
    assert all(a[3]>0 for a in R)
    for x in vertices(g['prefix']):assert all(a[3]>0 for a in pt(C,x))
    shift=tuple(int(a-b) for a,b in zip(ratio(C['0'][0]),ratio(R[0])))
    U,W=[sorted(set(V(k))|set(V(t))) for k,t in zip(g['knots'],g['refKnots'])]
    m,n=[a+b+1 for a,b in zip(g['deg'],g['refDeg'])]
    spans=[(a,b,c,d) for a,b in zip(U,U[1:]) for c,d in zip(W,W[1:])]
    data=[]
    for t in spans:
        A={k:interp(g,t,m,n,h,R,shift) for k,h in C.items()}
        r=lcm(*(y.denominator for h in A.values() for a in h for y in a))
        data.append({k:tuple(int(x*r) for a in h for x in a) for k,h in A.items()})
    return spans,m,n,shift,data
def table(A,x):
    s=prod(t.denominator for t in x)
    b=[int(s*factor(k,x)) for k in A]
    c=[sum(u*v for u,v in zip(b,z)) for z in zip(*A.values())]
    return list(zip(*[iter(c)]*4))
def hull(A,pref):
    r=1<<sum(map(len,pref))
    C=[]
    for v in vertices(pref):
        a=[int(r*factor(k,v)) for k in A]
        C.append([sum(u*b for u,b in zip(a,z)) for z in zip(*A.values())])
    a=[t for col in zip(*C) for t in (min(col),max(col))]
    return list(zip(*[iter(a)]*8))
def half(L):
    a=[];b=[];k=1<<(len(L)-1)
    while L:
        a.append(tuple(k*x for x in L[0]));b.append(tuple(k*x for x in L[-1]))
        k//=2;L=[tuple(x+y for x,y in zip(i,j)) for i,j in zip(L,L[1:])]
    return a,b[::-1]
def children(H,m,n):
    u=[half(H[i::n]) for i in range(n)]
    for i in (0,1):
        Z=[half(row) for row in zip(*(j[i] for j in u))]
        for j in (0,1):yield [q for z in Z for q in z[j]]
def cap2(h,c):
    return max(F(sum(max((l+w*s)**2,(r+w*s)**2) for l,r,s in zip(h[::2],h[1::2],c)),w*w) for w in h[6:8])
def checkgradient(H,m,n,c,mode):
    A=[tuple(x[2*i]+s*x[6] for i,s in enumerate(c))+(x[6],) for x in H]
    assert all(x[::2]==x[1::2] for x in H)
    dv=n if mode[0]=='u' else 1
    D=[tuple(y-x for x,y in zip(p,q)) for j,(p,q) in enumerate(zip(A,A[dv:]))
       if dv!=1 or j%n!=n-1]
    # Independent inclusion of every product term.
    def ends(U):return [(min(k),max(k)) for k in zip(*U)]
    r,e=ends(A),ends(D)
    test=min if mode[-1]=='+' else max
    b=sum(test(x*(t*y-z*x0) for x,t,y,z,x0 in product(r[j],r[3],e[j],e[3],r[j])) for j in range(3))
    assert b>0 if mode[-1]=='+' else b<0
def cover(g,src,pref,flag,p,kind='pass'):
    boxes,m,n,c,T=src;E,L=topology(g,flag)
    leaves=p['leaves'];seen=set()
    if kind=='peak':
        clip=p['segment']
        rect=V(p['rect'])
        assert all(line_range(w,rect)[0]>0 for w in L) and all(box(e,rect)[0]>0 for e in E)
        if clip=='left':assert rect[1]<F(1,2) and F(p['uv'][0])<=F(1,2)
        if clip=='right':assert rect[0]>F(1,2) and F(p['uv'][0])>=F(1,2)
    def visit(B,H,k):
        if k not in leaves:
            assert len(k)<24 and any(t.startswith(k) for t in leaves)
            a,b,r,s=B;u=(a+b)/2;v=(r+s)/2
            S=[x+y for x,y in product([(a,u),(u,b)],[(r,v),(v,s)])]
            for i,(Q,A) in enumerate(zip(S,children(H,m,n),strict=True)):visit(Q,A,k+str(i))
            return
        seen.add(k);v=leaves[k]
        if v=='p':
            t=max(cap2(a,c) for a in H)
            if kind=='pass':assert t<=F(p['hi2'])
            else:assert t<F(p['lo2'])
        elif v=='live':
            assert kind=='peak' and all(u<=w for u,w in [(rect[0],B[0]),(B[1],rect[1]),(rect[2],B[2]),(B[3],rect[3])])
            assert max(cap2(a,c) for a in H)<=F(p['hi2'])
        elif v=='s':
            assert kind=='peak' and ((clip=='left' and B[0]>=F(1,2)) or (clip=='right' and B[1]<=F(1,2)))
        elif v.startswith('h'):assert box(E[int(v[1:])],B)[1]<0
        elif v.startswith('o'):assert line_range(L[int(v[1:])],B)[1]<0
        else:
            assert v in ('u+','u-','v+','v-') and kind=='rim'
            checkgradient(H,m,n,c,v)
            assert all(line_range(w,B)[0]>0 for w in L)
            assert all(i==p['ellipse'] or not (lo<=0<=hi) for i,(lo,hi) in enumerate(box(e,B) for e in E))
    for i,(B,tab) in enumerate(zip(boxes,T)):visit(B,hull(tab,pref),str(i)+'/')
    assert seen==set(leaves)
def judge(g,src,pref,flag,p,tau):
    assert p['verdict'] in ('pass','reject')
    if p['method']=='point':
        q=V(p['uv']);assert kept(g,flag,q)
        vals=[deviation(g,x,q) for x in vertices(pref)]
        low=sum(max(F(0),min(z),-max(z))**2 for z in zip(*vals))
        assert low>=F(p['lo2'])>tau*tau and p['verdict']=='reject' and F(p['lower'])**2<=F(p['lo2'])
    elif p['method']=='cover':
        assert p['verdict']=='pass' and F(p['hi2'])<=F(p['upper'])**2 and F(p['upper'])<=tau
        cover(g,src,pref,flag,p)
    else:
        assert p['method']=='contact' and not pref and p['verdict']=='pass'
        E,L=topology(g,flag)
        t=F(p['radius'])**2
        assert (F(1,2),F(1,2),F(p['radius']),F(p['radius'])) in E
        a,b,c,d=V(p['gap']);Y=controls(g)['0'];Z=ref(g)
        assert g['deg']==g['refDeg']==[2,2] and len(Y)==len(Z)==9
        assert g['knots']==g['refKnots']
        assert all(z[:2]==y[:2] and z[3]==y[3] and z[2]<=y[2] for y,z in zip(Y,Z))
        for q in product([F(0),F(1,2),F(1)],repeat=2):
            r,s=[(y-F(1,2))**2 for y in q];z=eval4(g,Y,q)
            assert tau*z[3]-z[2]+eval4(g,Z,q,True)[2]==a+b*r+c*s+d*r*s
        assert a+c*t>=0 and c>=0 and b>=c and b+d*t>=c
        assert all(a+b*r+c*s+d*r*s>=0 for r,s in product([0,F(1,4)],[t,F(1,4)]))
