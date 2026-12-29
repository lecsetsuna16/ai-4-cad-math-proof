"""Independent audit: only the proposed correction shift.json is reused.
Exact interval coefficients in the algebraic root, fresh boxes/multipliers.
Python 3.11+, NumPy, no repository imports and no saved tree."""
from fractions import Fraction as R
from pathlib import Path
from math import comb,prod,lcm
from collections import defaultdict,Counter
from itertools import permutations
import numpy as np
import json,sys
if not __debug__: raise RuntimeError("Run without -O")
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('data')
def inv(x):return 960-1680*x*x+1036*x**4-225*x**6
# B'(v)=56+2880(v-7/12)^2.
lo,hi=R(5,4),R(13,10)
for _ in range(145):
    t=(lo+hi)/2
    if inv(t)>0:lo=t
    else:hi=t
assert inv(lo)>0>inv(hi) and R(1276,1000)>hi>lo>R(1275,1000)
assert (3-R(742,1000)**2)**2<6
print('h interval',lo,hi,'v ~',float(hi**-2))
L,Rt=R(-1276,1000),R(209,1000)
assert L < -hi and Rt>R(1484,1000)-lo
# e0,...,e4 deviations. Use 5 for h, 6 for normal variable.
def mul(A,B):
    C=Counter()
    for a,x in A.items():
        for b,y in B.items():C[tuple(sorted(a+b))]+=x*y
    return C
def roots():
    # First choose origin at left endpoint, translate by midpoint of interval 2.
    positions=[Counter()]
    for i in range(5):positions.append(positions[-1]+Counter({(5,):1,(i,):1}))
    mid={k:R(a,2) for k,a in (positions[2]+positions[3]).items()}
    C=Counter({():1})
    for r in positions:
        f=Counter(mid);f.subtract(r);f[6,]=1
        C=mul(C,f)
    T=Counter()
    for a,c in C.items():
        j=a.count(6)
        if j%2==0:T[tuple(i for i in a if i!=6)]+=c*prod(range(1,j,2))
    return Counter({a:R(c) for a,c in T.items() if c})
F=roots()
assert {a:c for a,c in F.items() if all(j==5 for j in a)}=={():15,(5,)*2:R(-105,4),(5,)*4:R(259,16),(5,)*6:R(-225,64)}
def interval(T):
    out=defaultdict(lambda:[R(0),R(0)])
    for a,x in T.items():
        b=tuple(i for i in a if i!=5);j=len(a)-len(b)
        s,t=sorted((x*lo**j,x*hi**j))
        out[b][0]+=s;out[b][1]+=t
    return out
g=Counter({a:c for a,c in F.items() if len(a)-a.count(5)==1})
gi=interval(g)
assert sum(b for a,b in gi.values())<-3
print('gradient sum upper',float(sum(b for a,b in gi.values())))
assert sum(b for a,b in gi.values()) < -R(381,100)
assert sum(max(abs(a),abs(b)) for a,b in gi.values()) < 25
assert R("0.614557502816775122244198889751736") < 1/hi**2 < 1/lo**2 < R("0.614557502816775122244198889751737")
D=Counter()
rows=json.loads((src/'shift.json').read_bytes())
assert len(rows)==58
for w,A,B in rows:
    for s,p in ((w,A),(-w,B)):
        assert 2<=len(p)<=5 and all(type(i)==int and 0<=i<=4 for i in p)
        for a in (p,[4-i for i in p]):D[tuple(sorted(a))]+=R(s,1000)
# Construct a four-variable potential V with D=V(e0..e3)-V(e1..e4).
res=D.copy();V=Counter()
for k in range(4):
    for a in sorted(list(res)):
        if a[0]!=k or not res[a]:continue
        c=res[a];assert a[-1]<4
        V[a]+=c;res[a]-=c;res[tuple(i+1 for i in a)]+=c
assert not any(res.values())
M=sum(abs(c)*(-L)**len(a) for a,c in V.items())
print('potential terms',len(V),'|boundary| <=',float(2*M))
assert 2*M < 1992
Q=g.copy();Q.update(D)
def centre():
    T=Counter({():1,(0,):R(-1,10),(1,):R(-2,25),(2,):R(27,200),(3,):R(-2,25),(4,):R(-1,10)})
    H=Q.copy();H.subtract(mul(T,F));H=interval(H)
    # Exact constant & linear vanish by the identity B(h^-2)=0 and construction of g.
    assert all(x<=0<=y for a,(x,y) in H.items() if len(a)<2)
    radius=R(1,1024)
    assert 0<1-sum(abs(c) for a,c in T.items() if a)*radius<1
    tail=sum(max(abs(x),abs(y))*radius**(len(a)-2) for a,(x,y) in H.items() if len(a)>2)
    assert tail<R(3,20)
    # Interval determinants of all leading principal minors at the algebraic root.
    def times(x,y):
        z=[a*b for a in x for b in y]
        return (min(z),max(z))
    A=[[tuple(c-R(17,100) if i==j else c/2 for c in H[tuple(sorted((i,j)))]) for i in range(5)] for j in range(5)]
    for k in range(1,6):
        d=0
        for p in permutations(range(k)):
            sign=(-1)**sum(a>b for i,b in enumerate(p) for a in p[:i])
            v=(sign,sign)
            for i,j in enumerate(p):v=times(v,A[i][j])
            d+=v[0]
        assert d>0
        print('leading minor',k,'lower ~',float(d))
    print('centre tail upper ~',float(tail))
centre()
U=Q.copy()
for j in range(5):U[j,j]-=R(1,100)
# Tensor power coefficients -> Bernstein via exact scaled integer interval matrices.
# Use varying split order, our own branch decisions, no blocks.json.
dims=(6,6,7,6,6)
scale=1<<45
def net(T,dims=dims):
    P=interval(T)
    den=lcm(*(x.denominator for v in P.values() for x in v))
    X=np.zeros(dims,dtype=object);Y=X.copy()
    for a,(x,y) in P.items():
        b=tuple(a.count(i) for i in range(len(dims)));assert len(a)==sum(b)
        X[b]=int(x*den);Y[b]=int(y*den)
    for axis,n in enumerate(dims):
        def entry(i,j):return sum(R(comb(i,k)*comb(j,k),comb(n-1,k))*L**(j-k)*(Rt-L)**k for k in range(min(i,j)+1))
        A=[[entry(i,j) for j in range(n)] for i in range(n)]
        m=lcm(*(v.denominator for row in A for v in row));den*=m
        W=np.array([[int(x*m) for x in row] for row in A],dtype=object)
        P1=np.maximum(W,0);N1=np.minimum(W,0)
        def apply(A,x):return np.moveaxis(np.tensordot(A,x,axes=(1,axis)),0,axis)
        X,Y=apply(P1,X)+apply(N1,Y),apply(N1,X)+apply(P1,Y)
    assert all(a<=b for a,b in zip(X.flat,Y.flat))
    T=X*scale//den
    assert max(abs(int(t)) for t in T.flat)<(2**51 if len(dims)==5 else 2**61)
    return T.astype(np.int64)
# Sharpen the finite-window cost: absorb the linear boundary terms into
# the potential. Q(e)=G*e2+W(e0..e3)-W(e1..e4).
G=Counter()
for a,c in g.items():G[tuple(j for j in a if j==5)]+=c
W=V.copy()
for a,c in g.items():
    j=a[0]
    for i in range(min(2,j),max(2,j)):W[(i,)+a[1:]]+=c*(1 if j<2 else -1)
test=W.copy()
for a,c in W.items():
    assert 4 not in a
    test[tuple(i+1 if i!=5 else i for i in a)]-=c
for a,c in G.items():test[(2,)+a]+=c
test.subtract(Q)
assert not any(test.values())
# Sum over s-4 windows. Left boundary W-G*(x0+x1); right is its reversal.
upper=[]
for side in range(2):
    boundary=Counter({a:(-1 if side else 1)*v for a,v in W.items()})
    for j in [2*side,2*side+1]:
        for a,c in G.items():boundary[(j,)+a]-=c
    v=net({a:-c for a,c in boundary.items()},(6,)*4)
    upper.append(-R(int(v.min()),scale))
cost=1+sum(upper)/(lo*R(381,100))
assert all(0<x<R(4503,1000) for x in upper) and cost<R(286,100)
assert 1+4*(R(1484,1000)/lo-1)<R(286,100) # s<5
print('boundary upper',list(map(float,upper)),'window loss upper',float(cost))
A=net(U);B=net({a:-c for a,c in F.items()})
# All lower bounds are rounded down, de Casteljau uses pairwise mean floors.
def halve(T,j):
    m=np.moveaxis(T,j,0);left=np.empty_like(m);right=left.copy()
    for k in range(len(m)):
        left[k]=m[0];right[-1-k]=m[-1]
        if len(m)>1:m=(m[:-1]+m[1:])//2
    return np.moveaxis(left,0,j),np.moveaxis(right,0,j)
# Check Q-.01||e||^2 - u F. Split multiplier into integer and fractional parts.
# All products fit: |A|,|B| <=2^51, k <= 2^27, 2^27*2^27 < 2^63.
den=1<<27
def works(a,b,k):
    if not 0<=k<=32*den:return False
    q,r=divmod(k,den)
    return (a+q*b+r*(b>>27)+((r*(b&(den-1)))>>27)).min()>=0
stats=Counter();depth=0;maxk=0;eps=scale
def visit(a,b,box,level):
    global depth,maxk,eps
    depth=max(depth,level)
    assert level<100
    if a.min()>=0:stats['direct']+=1;return
    if b.min()>0:
        stats['excluded']+=1;eps=min(eps,int(b.min()));return
    if all(max(abs(x),abs(y))<=R(1,1024) for x,y in box):
        stats['central']+=1;return
    # Float arithmetic may propose a multiplier, never decide validity.
    if works(a,b,den):
        stats['lambda=1']+=1;maxk=max(maxk,den);return
    pos=b>0;neg=b<0
    if pos.any():
        lb=max(0.,float(np.max(-a[pos]/b[pos])))
        ub=min(32.,float(np.min(-a[neg]/b[neg]))) if neg.any() else 32.
        if lb<=ub:
            k=round((lb+ub)*den/2)
            if works(a,b,k):
                stats['multiplier']+=1;maxk=max(maxk,k);return
    ax=max(range(5),key=lambda j:(box[j][1]-box[j][0])*(7,10,14,10,7)[j])
    x,y=box[ax];mid=(x+y)/2
    for AA,BB,z in zip(halve(a,ax),halve(b,ax),[(x,mid),(mid,y)]):
        visit(AA,BB,box[:ax]+[z]+box[ax+1:],level+1)
visit(A,B,[(L,Rt)]*5,0)
print('fresh partition PASS',dict(stats),'leaves',sum(stats.values()),'depth',depth)
print('robust implication for F >= -',R(eps,2*scale),'multiplier <=',max(2,R(maxk,den)))
assert maxk<=2*den and R(eps,2*scale)>R(6,100000)
print('PASS: robustness 0.00006 at multiplier 2; L/h - 2.86 <= N6(L) <= floor(L/h)')
