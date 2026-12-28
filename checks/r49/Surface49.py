"""Public geometry compiler and direct registered evaluation. No source table."""
from fractions import Fraction as F
from math import comb,prod,lcm
from itertools import product
from functools import lru_cache
import json

def wire(x):
    return json.dumps(x,default=str,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def plain(x):return json.loads(wire(x))
def vec(a):return tuple(map(F,a))
def homogeneous(net):
    return [tuple(1000*w*x for x in (a,b,c))+(w,) for a,b,c,w in map(vec,net)]
def cart(n):
    return [[x/(1000*w),y/(1000*w),z/(1000*w),w] for x,y,z,w in n]
def law(fun,d):
    # Multilinear interpolation on a public parametric control law (NOT on measurements)
    L=[homogeneous(fun(*[F((m>>i)&1) for i in range(d)])) for m in range(2**d)]
    for j in range(d):
        for m in range(2**d):
            if (m>>j)&1:L[m]=[tuple(a-b for a,b in zip(x,y)) for x,y in zip(L[m],L[m^(1<<j)])]
    return {str(m):z for m,z in enumerate(L) if any(any(x) for x in z)}
def coeff(m,p):return prod(t for i,t in enumerate(p) if (int(m)>>i)&1)
def actual(g,p):
    L=[(coeff(m,p),list(map(vec,n))) for m,n in g['terms'].items()]
    return cart([tuple(sum(h*z[i][j] for h,z in L) for j in range(4)) for i in range(len(L[0][1]))])
def interval(s):
    return F(int(s or '0',2),2**len(s)),F(1+int(s or '0',2),2**len(s))
def vertices(pref):return product(*(interval(s) for s in pref))
def code(t,b):
    assert 0<=t<1
    return format(int(t*(1<<b)),'0%db'%b) if b else ''
def bd(q,E):
    x,y,r,t=E;u,v=q
    return ((u-x)/r)**2+((v-y)/t)**2-1
def edges(o):
    return list(zip(o,o[1:]+o[:1]))
def line(a,b,q):
    return (b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0])
def conic(e):
    # CW rational quadratic. Each triple is homogeneous in the original UV.
    x,y,r,t=e
    def xy(i,j,w):return (x*w+i*r,y*w+j*t,w)
    pieces=[]
    for (a,b),(c,d) in edges([(1,0),(0,-1),(-1,0),(0,1)]):
        pieces.append([xy(a,b,1),xy(a+c,b+d,1),xy(2*c,2*d,2)])
    return pieces
def ringpoint(e,part,t):
    x,y,r,s=e
    u,v=(1-t*t)/(1+t*t),-2*t/(1+t*t)
    for _ in range(part):u,v=v,-u
    return (x+r*u,y+s*v)

class Trim:
    def __init__(self,g,flag):
        T=g['trim']
        self.P=list(map(vec,T['ccw']))
        self.E=list(map(vec,T['cw']))
        self.opt=vec(T['option']) if T['option'] else None
        self.flag=flag
        if self.opt and flag==1:self.E.append(self.opt)
        self.test=self.E+([self.opt] if self.opt and flag is None else [])
        self.H=edges(self.P)
    def keep(self,q,must=True):
        return (all(line(a,b,q)>=0 for a,b in self.H) and
                all(bd(q,e)>=0 for e in (self.test if must else self.E)))
    def out(self,B):
        # only if every point is excluded by one common strict inequality
        v=corners(B)
        for i,e in enumerate(self.E):
            if all(bd(q,e)<0 for q in v):return 'h'+str(i)
        for i,(a,b) in enumerate(self.H):
            if all(line(a,b,q)<0 for q in v):return 'o'+str(i)
        return ''
def corners(B):
    a,b,c,d=B
    return [(a,c),(a,d),(b,c),(b,d)]
def boxes(B):
    a,b,c,d=B;e=(a+b)/2;f=(c+d)/2
    return [(u,v,x,y) for u,v in ((a,e),(e,b)) for x,y in ((c,f),(f,d))]

@lru_cache(None)
def basis(t,k,x):
    # Standard clamped nonperiodic case.
    f=[F(a<=x<b or a<x==b==1) for a,b in zip(t,t[1:])]
    for m in range(1,k+1):
        f=[(f[i]*(x-t[i])/(t[i+m]-t[i]) if t[i+m]>t[i] else 0)
           +(f[i+1]*(t[i+m+1]-x)/(t[i+m+1]-t[i+1]) if t[i+m+1]>t[i+1] else 0)
           for i in range(len(f)-1)]
    assert sum(f)==1 and min(f)>=0
    return tuple(f)
def evalnet(K,d,net,q):
    A=[basis(vec(t),p,x) for t,p,x in zip(K,d,q)]
    h=[a*b*w for (a,b),(*_,w) in zip(product(*A),net,strict=True)]
    return tuple(sum(v*z[j] for v,z in zip(h,net))/sum(h) for j in range(3))
def delta(g,net,q):
    a=evalnet(g['knots'],g['deg'],net,q)
    b=evalnet(g['refKnots'],g['refDeg'],list(map(vec,g['ref'])),q)
    return tuple(1000*(x-y) for x,y in zip(a,b))

# Span restriction by Cox recursion in Bernstein form. The union of both knot
# sets defines spans even when one side has no knot there.
def extract(t,p,x,y):
    f=[[F(a<y and x<b and b>a)] for a,b in zip(t,t[1:])]
    for m in range(1,p+1):
        z=[]
        for i in range(len(f)-1):
            row=[F(0)]*(m+1)
            for l,r,a,b,C in [(t[i],t[i+m],x-t[i],y-t[i],f[i]),
                        (t[i+1],t[i+m+1],t[i+m+1]-x,t[i+m+1]-y,f[i+1])]:
                if l==r:continue
                for j,h in enumerate(C):
                    row[j]+=h*a*(m-j)/(m*(r-l))
                    row[j+1]+=h*b*(j+1)/(m*(r-l))
            z.append(row)
        f=z
    return [[(i,v) for i,v in enumerate(row) if v] for row in zip(*f)]
def restrict(net,mat,nv):
    return [tuple(sum(a*b*net[i*nv+j][k] for i,a in A for j,b in B) for k in range(4))
            for A in mat[0] for B in mat[1]]
def cross(Z,R,d,e):
    # D0*N - D*N0 in um; last entry D*D0
    m,n=[p+q+1 for p,q in zip(d,e)]
    H=[[F(0)]*4 for i in range(m*n)]
    for i,z in enumerate(Z):
        a,b=divmod(i,d[1]+1)
        if not any(z):continue
        for j,r in enumerate(R):
            c,h=divmod(j,e[1]+1)
            w=F(comb(d[0],a)*comb(e[0],c)*comb(d[1],b)*comb(e[1],h),
                comb(m-1,a+c)*comb(n-1,b+h))
            u=H[(a+c)*n+b+h]
            for k in (0,1,2):u[k]+=w*(r[3]*z[k]-z[3]*r[k])
            u[3]+=w*z[3]*r[3]
    return H
def prepare(g):
    K,T=list(map(vec,g['knots'])),list(map(vec,g['refKnots']))
    d,e=g['deg'],g['refDeg']
    for ks,ds in ((K,d),(T,e)):
        for h,p in zip(ks,ds):
            assert tuple(sorted(h))==h and 1<=p<=6
            assert h[0]==0 and h[-1]==1 and h.count(0)==h.count(1)==p+1
            assert all(h.count(x)<=p for x in set(h)-{0,1})
    I=[sorted(set(u)|set(v)) for u,v in zip(K,T)]
    blocks=[(a,b,c,d0) for a,b in zip(I[0],I[0][1:]) for c,d0 in zip(I[1],I[1][1:])]
    R=homogeneous(g['ref'])
    P={int(m):list(map(vec,z)) for m,z in g['terms'].items()}
    q=len(g['prefix']);assert all(0<=m<1<<q for m in P)
    assert len(R)==prod(len(h)-p-1 for h,p in zip(T,e))
    assert all(len(z)==prod(len(h)-p-1 for h,p in zip(K,d)) for z in P.values())
    assert all(w>0 for *_,w in R)
    for p in vertices(g['prefix']):
        val={m:coeff(m,p) for m in P}
        assert all(sum(a*P[m][i][3] for m,a in val.items())>0 for i in range(len(P[0])))
    # center is a fixed public vector, selected from public coefficients only
    c0=tuple(int(P[0][0][j]/P[0][0][3]-R[0][j]/R[0][3]) for j in range(3)) if P[0][0][3]>0 else (0,0,0)
    data=[]
    for B in blocks:
        A=[extract(a,p,*b) for a,p,b in zip(K,d,(B[:2],B[2:]))]
        C=[extract(a,p,*b) for a,p,b in zip(T,e,(B[:2],B[2:]))]
        ref=restrict(R,C,len(T[1])-e[1]-1)
        tab={}
        for m,z in P.items():
            v=cross(restrict(z,A,len(K[1])-d[1]-1),ref,d,e)
            tab[m]=[tuple(a[j]-c0[j]*a[3] for j in range(3))+(a[3],) for a in v]
        scale=lcm(*(y.denominator for v in tab.values() for a in v for y in a))
        data.append({m:[int(y*scale) for a in v for y in a] for m,v in tab.items()})
    return blocks,tuple(a+b+1 for a,b in zip(d,e)),c0,data

def envelope(tab,pref):
    # Interval endpoints by all corner evaluations of the true multi-affine law.
    dens=1<<sum(map(len,pref));arr=[]
    for p in vertices(pref):
        factors=[int(coeff(m,p)*dens) for m in tab]
        arr.append([sum(x*z for x,z in zip(factors,row)) for row in zip(*tab.values())])
    bounds=[(min(c),max(c)) for c in zip(*arr)]
    t=[sum(bounds[i:i+4],()) for i in range(0,len(bounds),4)]
    assert all(a[6]>0 for a in t)
    return t
@lru_cache(None)
def rows(n):
    L=tuple(tuple((comb(i,j)<<(n-1-i)) if j<=i else 0 for j in range(n)) for i in range(n))
    return L+tuple(tuple(reversed(r)) for r in reversed(L))
def splitline(v):
    return [tuple(sum(a*b for a,b in zip(r,z) if a) for z in zip(*v)) for r in rows(len(v))]
def split(A,mn):
    m,n=mn
    z=[splitline(A[i:i+n]) for i in range(0,m*n,n)]
    T=[splitline(col) for col in zip(*z)]
    return [[T[j][i] for i in range(a,a+m) for j in range(b,b+n)]
            for a in (0,m) for b in (0,n)]
