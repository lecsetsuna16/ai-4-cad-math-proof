"""Representation audit on explicitly parametrised rational patches. No model inference."""
import itertools,json,csv,struct
from fractions import Fraction as F
from pathlib import Path
from functools import lru_cache
def K(r):return (0,0,0,r,1,1,1)
def f32(x):return struct.unpack('<f',struct.pack('<f',float(x)))[0]
def plus(p,q,s):return tuple((1-s)*x+s*y for x,y in zip(p,q))
def make(h=8,w=F(3,4),r=F(1,4),s=F(1,2),d=1,common=1,trim=0):
    def point(i,j):
        t=common*(w if i==1 else F(1))
        z=(F(8)if j==1 else F(h))if i==1 and j in (1,2)else F(0)
        return (i*d*t,j*d*t,z*d*t/1000,t)
    return K(r),K(s),tuple(tuple(point(i,j)for j in range(4))for i in range(4)),False,(F(trim),0,1,1),d
def transpose(M):
    u,v,P,a,t,d=M
    return v,u,tuple(zip(*P)),not a,(t[1],t[0],t[3],t[2]),d
def register(M):
    if M[3]:M=transpose(M)
    assert not M[3]
    return M
def insert(M):
    u,v,P,a,t,d=M
    r=u[3];b=F(5,8);assert r<b<1
    Q=tuple(tuple(plus(x,y,s)for x,y in zip(P[i-1],P[i]))for i,s in [(2,b),(3,(b-r)/(1-r))])
    return tuple(sorted(u+(b,))),v,P[:2]+Q+P[3:],a,t,d
@lru_cache(None)
def basis(T,x):
    x=F(x)
    s=[int(i<=x<j or x==1==j and i<1) for i,j in zip(T,T[1:])]
    for k in (1,2):
        s=[(s[i]*(x-T[i])/(T[i+k]-T[i])if T[i+k]>T[i]else 0)+
           (s[i+1]*(T[i+k+1]-x)/(T[i+k+1]-T[i+1])if T[i+k+1]>T[i+1]else 0) for i in range(len(s)-1)]
    assert min(s)>=0 and sum(s)==1
    return tuple(s)
def combo(w,p):
    return tuple(sum(x*y for x,y in zip(w,t)if x)for t in zip(*p))
@lru_cache(None)
def along(P,U,x):return tuple(combo(basis(U,x),r)for r in zip(*P))
def xyzw(M,x,y):
    u,v,P=M[:3]
    return combo(basis(v,y),along(P,u,x))
def cart(t):return tuple(s/t[-1]for s in t[:-1])
def same(A,B):
    """A common registered chart, fixed full degree, possibly different refinements."""
    A=register(A);B=register(B)
    if A[4]!=B[4]:return False
    def cuts(a,b,lo,hi):
        w=sorted(t for t in set(a+b+(lo,hi))if lo<=t<=hi)
        return sorted(set(x+(y-x)*F(i,4)for x,y in zip(w,w[1:])for i in range(5)))
    p,q,r,s=A[4]
    for x,y in itertools.product(cuts(A[0],B[0],p,r),cuts(A[1],B[1],q,s)):
        X=xyzw(A,x,y);Y=xyzw(B,x,y)
        assert X[3]>0 and Y[3]>0
        if any(v*Y[3]!=w*X[3]for v,w in zip(X,Y)):return False
    return True
def pointset(M,kernel):
    if kernel=='UV':
        p,q,r,s=M[4]
        return tuple(cart(xyzw(M,p+(r-p)*F(i,31),q+(s-q)*F(j,31)))for i,j in itertools.product(range(32),repeat=2))
    return tuple(cart(t)+(t[-1],)for row in M[2]for t in row)
def sides(d,kernel):
    n=32 if kernel=='UV'else 2
    def pt(l,i,j):
        x,y=3*d*F(i,n-1),3*d*F(j,n-1)
        a=[(x,y,-3*F(d,2)),(0,x,-y/2),(3*d,x,-y/2),(x,0,-y/2),(x,3*d,-y/2)][l]
        return tuple(map(F,a))+(()if kernel=='UV'else(F(1),))
    return [tuple(pt(l,i,j)for i,j in itertools.product(range(n),repeat=2))for l in range(5)]
def normalize(Ts):
    c=list(zip(*(t[:3]for p in Ts for t in p)))
    scale=max(max(y)-min(y)for y in c);ctr=[(min(y)+max(y))/2 for y in c]
    return [tuple(tuple((s-v)*2/scale for s,v in zip(t[:3],ctr))+((2*t[3]-1,) if len(t)==4 else ())for t in p)for p in Ts]
def pack(v,b=6,nested=False):
    if nested:
        return min((1<<b)-1,max(0,(v+1)*(1<<b)//2))
    m=(1<<b)-1
    return int(max(0,min(m,f32(f32(1+f32(v))*m)/2)))
@lru_cache(None)
def group(M,kernel,whole=False,b=6,nested=False,ordered=False):
    if whole:assert M[4]==(0,0,1,1)
    Ts=[pointset(M,kernel)]+(sides(M[5],kernel)if whole else [])
    out=[]
    for l,T in enumerate(normalize(Ts)):
        if kernel=='UV':
            Q=tuple(pack(v,b) for row in T for v in row)
        else:
            n,k=(2,2)if l else (len(M[2]),len(M[2][0]))
            Q=tuple(pack(v,b,nested)for i,j in itertools.product(range(10),repeat=2)for v in (T[i*k+j]if i<n and j<k else (-1,)*4))
            if ordered:Q=(Q,((0,0,1,1),)*2 if l else M[:2])
        out.append(Q)
    return tuple(sorted(out))
def entries():
    """Targets are computed separately and never appended to representations."""
    a=F(1,4);b=F(3,4)
    g=make(0);t=make();A=make(s=b);B=make(r=b,s=a)
    f=F(9,2);h=make(f);p=F(64,13)
    w=F(3,8)
    X=make(trim=F(1,2));Y=make(0,d=2)
    yield 'height',g,t,F(4),F(6)
    yield 'near',h,make(5),p,F(96,19)
    yield 'uv',A,B,F(6),F(4)
    yield 'weight',make(w=F(159,256),r=w),make(w=F(161,256),r=w),F(424,85),F(1288,257)
    yield 'knot',make(w=F(5,8),r=F(47,128)),make(w=F(5,8),r=F(49,128)),F(640,127),F(640,129)
    yield 'physical_scale',g,Y,F(4),F(8)
    yield 'trim',t,X,F(6),F(24,11)
    yield 'same_pass',g,make(2),F(4),F(48,11)
    yield 'same_fail',t,make(6),F(6),F(16,3)
    yield 'transpose',h,transpose(h),p,p
    yield 'trim_transpose',X,transpose(X),F(24,11),F(24,11)
    yield 'insertion',h,insert(h),p,p
    yield 'homogeneous',h,make(f,common=F(1,2)),p,p
    yield 'composite',h,transpose(insert(make(f,common=F(1,2)))),p,p
def quant(H,n,b):
    t=(H+1496)/3000
    return ((2**n-1)*t)//1,pack(2*t-1,n),pack(2*t-1,b,True)
def prefix(h,k,mode):
    t=(h+1496)/3000
    x={'raw':h/8,'old':63*t-31,'unit':t}[mode]
    return min(2**k-1,x*(2**k)//1)
def qr():
    a,b=F(9,2),F(5)
    sig=[]
    for k in range(1,14):
        y=[quant(x,k,k)for x in (a,b)];assert all(x==z for x,z,t in y)
        sig.append([k,*[int(j[0])for j in y],*[int(j[2])for j in y]])
    print('bins',sig[9:])
    t=F(24,5)
    for m in ['raw','old','unit']:
        first=lambda x,y: next(k for k in range(1,32)if prefix(x,k,m)!=prefix(y,k,m))
        print('pair, known lower good, upper bad',m,first(a,b),first(a,t),first(t,b))
    assert round(47/128,1)==round(49/128,1)
    assert F(96,24-a)==F(64,13)
    assert max(F(96)/(24-k)-F(96)/(24-j)for j,k in ((a,F(19,4)),(F(19,4),b)))<F(2,25)<F(96,19)-F(64,13)
    Path('Codes46.json').write_text(json.dumps(sig))
def run():
    qr()
    names=['Brep6','Nurbs6','Nurbs6_UV','nest6_UV','nest12_UV','exactPullback']
    rows=[]
    for key,A,B,x,y in entries():
        for whole in ([False,True]if A[4]==B[4]==(0,0,1,1)else [False]):
            match=same(A,B)
            assert match==(key in ['insertion','homogeneous','transpose','composite','trim_transpose'])
            assert not match or x==y
            k=('solid'if whole else 'face')
            a=[group(A,'UV',whole)==group(B,'UV',whole)]
            for b,n,o in [(6,False,False),(6,False,True),(6,True,True),(12,True,True)]:
                a.append(group(A,'P',whole,b,n,o)==group(B,'P',whole,b,n,o))
            a.append(match)
            rows.append([k,key,str(x),str(y),int((x<=5)!=(y<=5)),*map(int,a)])
            if key in ('near','height'):assert a[1]and a[2]
            if key=='near':
                assert [group(A,'P',whole,i)==group(B,'P',whole,i)for i in (11,12,13)]==([False,True,False] if not whole else [True,False,False])
    for typ in ('face','solid'):
        S=[r for r in rows if r[0]==typ]
        print(typ,len(S),'opposite',sum(r[4]for r in S),'equivalent',sum(r[-1]for r in S))
        for j,name in enumerate(names):
            print(name,'opposite merged, equal geometry split, same label unequal geometry merged',
               sum(r[4]*r[j+5]for r in S),sum(r[-1]*(1-r[j+5])for r in S),sum((1-r[-1])*(1-r[4])*r[j+5]for r in S))
    with open('Ablation46.csv','w',encoding='utf8',newline='')as f:
        c=csv.writer(f);c.writerow(['object','change','left_um','right_um','opposite',*names]);c.writerows(rows)
if __name__=='__main__':run()
