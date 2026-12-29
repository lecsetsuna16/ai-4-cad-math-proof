"""Whole-edge tests by exact univariate polynomial composition. No source parameters."""
from fractions import Fraction as Q
from math import comb,lcm,gcd,isqrt
from itertools import product
from functools import lru_cache
from Shell51 import V
O=()
I=(Q(1),)
def trim(p):
    i=len(p)
    while i and not p[i-1]:i-=1
    return tuple(p[:i])
def add(a,b):
    if not a:return b
    if not b:return a
    n=min(len(a),len(b))
    return trim(tuple(a[j]+b[j] for j in range(n))+a[n:]+b[n:])
def scale(a,s):
    if not s:return O
    return a if s==1 else tuple(x*s for x in a)
def sub(a,b):return add(a,scale(b,-1))
def mul(a,b):
    if not a or not b:return O
    if len(a)==1:return scale(b,a[0])
    if len(b)==1:return scale(a,b[0])
    z=[0]*(len(a)+len(b)-1)
    for i,p in enumerate(a):
        if p:
            for j,q in enumerate(b):
                if q:z[i+j]+=p*q
    return trim(z)
def times(*f):
    s=I
    for p in f:s=mul(s,p)
    return s
def plus(seq):
    out=O
    for p in seq:out=add(out,p)
    return out
def sq(p):return mul(p,p)
def val(p,x):
    y=Q(0)
    for a in reversed(p):y=a+x*y
    return y
def vval(P,x):return tuple(val(p,x) for p in P)
def der(p):return trim([i*v for i,v in enumerate(p)][1:])
def power(p,n):
    f=I
    for j in range(n):f=mul(f,p)
    return f
def div(a,b):
    assert b
    z=[0]*max(0,len(a)-len(b)+1)
    while len(a)>=len(b):
        k=len(a)-len(b);x=Q(a[-1],b[-1])
        z[k]=x;a=sub(a,(0,)*k+scale(b,x))
    return trim(z),a
def prim(p):
    if not p:return O
    d=lcm(*(c.denominator for c in p))
    t=[int(d*x) for x in p];g=gcd(*t)
    return tuple(Q(a//g) for a in t)
def reduce_frac(p,q):
    if not p:return O,I
    a,b=prim(p),prim(q)
    while b:a,b=b,prim(div(a,b)[1])
    u,r=div(p,a);v,s=div(q,a)
    assert not r and not s
    w=next(c for c in v if c)
    return scale(u,1/w),scale(v,1/w)
def vsub(A,B):return tuple(sub(a,b) for a,b in zip(A,B))
def vc(u,p):return tuple(mul(z,p) for z in u)
def dot(A,B):return plus(mul(a,b) for a,b in zip(A,B))
def norm2(A):return dot(A,A)
def cross(A,B):return tuple(sub(mul(A[i],B[j]),mul(A[j],B[i])) for i,j in ((1,2),(2,0),(0,1)))
def det(a,b,i,j):return sub(mul(a[i],b[j]),mul(a[j],b[i]))
def span(t,K):
    assert K[0]<=t<=K[-1]
    return min(len(K)-2,max(j for j,q in enumerate(K) if t>=q))
def basis(n,p,w):
    return [scale(mul(power(p,i),power(sub(w,p),n-i)),comb(n,i)) for i in range(n+1)]
def Cpoly(C,t):
    K=V(C['breaks']);n=C['deg'];k=span(t,K)
    P=list(map(V,C['H'][k*n:k*n+n+1]))
    U=basis(n,scale((-K[k],Q(1)),1/(K[k+1]-K[k])),I)
    return tuple(plus(scale(u,h) for u,h in zip(U,row)) for row in zip(*P))
def cart(P,t):
    y=vval(P,t);assert y[-1]>0
    return tuple(a/y[-1] for a in y[:-1])
def intervals(F,pc):
    cuts=set(V(pc['breaks']))
    for a,b in zip(V(pc['breaks']),V(pc['breaks'])[1:]):
        H=Cpoly(pc,(a+b)/2)
        for h,K in zip(H[:2],F['breaks']):
            for t in V(K)[1:-1]:
                z=sub(h,scale(H[2],t))
                if len(z)>2:z=reduce_frac(z,H[2])[0]
                if len(z)<=1:continue
                if len(z)!=2:
                    h=bern(z,a,b)
                    if min(h)>=0 or max(h)<=0:continue
                    raise ValueError('need certified nonlinear knot preimages')
                u=-z[0]/z[1]
                if a<u<b:cuts.add(u)
    return cuts
def block(f,i,j):
    p,q=f['deg'];K,L=f['breaks'];w=(len(L)-1)*q+1;h=(len(K)-1)*p+1-int(f['periodic_u'])
    assert len(f['H'])==h*w
    return [[V(f['H'][((p*i+a)%h)*w+j*q+b]) for b in range(q+1)] for a in range(p+1)]
def db(P,D,axis):
    if axis:P=list(zip(*P))
    M=[[[D*(len(P)-1)*(y-x) for x,y in zip(a,b)] for a,b in zip(row,col)] for row,col in zip(P,P[1:])]
    return list(zip(*M)) if axis and M else M
def jet(f,pc,m):
    # Evaluate homogeneous control partials before composition. All tenors share pc[2]^(p+q).
    p,q=f['deg'];U,W=map(V,f['breaks']);u,v=cart(pc,m)
    i=span(u,U);j=span(v,W)
    a=1/(U[i+1]-U[i]);b=1/(W[j+1]-W[j])
    X=scale(sub(pc[0],scale(pc[2],U[i])),a);Y=scale(sub(pc[1],scale(pc[2],W[j])),b)
    A=block(f,i,j)
    def D(s,t):
        if s>p or t>q:return (O,)*4
        L=basis(p-s,X,pc[2]);R=basis(q-t,Y,pc[2]);e=power(pc[2],s+t)
        Z=A
        for _ in range(s):Z=db(Z,a,0)
        for _ in range(t):Z=db(Z,b,1)
        terms=[(times(l,r,e),z) for l,row in zip(L,Z) if l for r,z in zip(R,row) if r]
        return tuple(plus(scale(w,z[k]) for w,z in terms) for k in range(4))
    P=D(0,0)
    def num(s,t):
        h=D(s,t)
        return vsub(vc(h[:3],P[3]),vc(P[:3],h[3]))
    Su=num(1,0);Sv=num(0,1)
    N=tuple(scale(z,f['sense']) for z in cross(Su,Sv))
    return P,Su,Sv,N,[num(2,0),num(1,1),num(0,2)]
def trace(j,N):
    P,X,Y,C,M=j
    h,l,r=[dot(N,m) for m in M]
    z=plus((mul(norm2(Y),h),scale(mul(dot(X,Y),l),-2),mul(norm2(X),r)))
    return mul(sq(P[3]),z),norm2(C)
def forms(A,B):
    P,X,Y,N,M=A
    U,v,w,_,L=B
    i,j=next((i,j) for i,j in [(0,1),(1,2),(2,0)] if det(X,Y,i,j))
    D=det(X,Y,i,j)
    R=[(det(k,Y,i,j),det(X,k,i,j)) for k in (v,w)]
    a,b,c=[dot(N,k) for k in M];errs=[]
    for (u,v),h in zip([(0,0),(0,1),(1,1)],L):
        g,k=R[u];l,t=R[v]
        z=plus((times(g,l,a),mul(add(mul(g,t),mul(k,l)),b),times(k,t,c)))
        errs.append(sub(times(sq(D),sq(U[3]),dot(N,h)),mul(sq(P[3]),z)))
    return errs
def checksegment(A,B,C,m,full=True):
    x=A[0];y=B[0];n=A[3];p=B[3]
    M=vsub(vc(x[:3],y[3]),vc(y[:3],x[3]))
    loss=[vsub(vc(z[:3],C[3]),vc(C[:3],z[3])) for z in (x,y)]
    if any(M) or any(any(l) for l in loss):
        if any(M):f=norm2(M);g=sq(mul(x[3],y[3]))
        else:
            k=next(i for i,h in enumerate(loss) if any(h))
            f=norm2(loss[k]);g=sq(mul([x,y][k][3],C[3]))
        return 'gap',reduce_frac(f,g),[]
    assert any(n) and any(p)
    c=cross(n,p);b=dot(n,p)
    if any(c):
        if not full:return 'G0',None,[]
        # The caller must check b>0 everywhere before interpreting tan^2.
        return 'G0',reduce_frac(norm2(c),sq(b)) if b else None,[]
    if val(b,m)<=0:return 'opposed',None,[]
    err=forms(A,B)
    ta,da=trace(A,n);tb,db0=trace(B,n)
    k=sub(mul(ta,db0),mul(tb,da))
    assert bool(k)==any(bool(i) for i in err)
    if not k:return 'G2',(O,I),[False]*3
    return 'G1',reduce_frac(sq(k),mul(sq(mul(da,db0)),da)),list(map(bool,err))
def restriction(f1,f2,p1,p2,c,full=True):
    K=sorted(intervals(f1,p1)|intervals(f2,p2)|set(V(c['breaks'])))
    rows=[]
    for a,b in zip(K,K[1:]):
        m=(a+b)/2
        A,B=[jet(f,Cpoly(p,m),m) for f,p in [(f1,p1),(f2,p2)]]
        g,F,Y=checksegment(A,B,Cpoly(c,m),m,full)
        rows.append(dict(start=a,end=b,grade=g,ratio=F,II=Y,
                         oriented_dot=dot(A[3],B[3]) if full and g=='G0' else None))
    return rows
def bern(p,a,b):
    # global monomials to local Bernstein
    n=len(p)-1
    if n<0:return [Q(0)]
    A=[sum(p[k]*comb(k,j)*a**(k-j) for k in range(j,n+1))*(b-a)**j for j in range(n+1)]
    return [sum(A[k]*Q(comb(i,k),comb(n,k)) for k in range(i+1)) for i in range(n+1)]
def halves(P):
    a=[];b=[]
    while P:
        a.append(P[0]);b.append(P[-1])
        P=[(x+y)/2 for x,y in zip(P,P[1:])]
    return a,b[::-1]
def positive(p,a,b,k=16):
    def go(z,t):
        if min(z)>0:return True
        if z[0]<=0 or z[-1]<=0 or t==0:return False
        return all(go(h,t-1) for h in halves(z))
    return go(bern(p,a,b),k)
def isolate(p,a,b,steps):
    # Every nonzero interval branch is accounted for. A narrow box may contain
    # several roots; its range bounds remain valid irrespective of their count.
    hits=set()
    if not p:return []
    def go(z,x,y,n):
        if z[0]==0:hits.add((x,x))
        if z[-1]==0:hits.add((y,y))
        if min(z)>=0 or max(z)<=0:return
        if not n:hits.add((x,y));return
        L,R=halves(z);m=(x+y)/2
        go(L,x,m,n-1);go(R,m,y,n-1)
    go(bern(p,a,b),a,b,steps)
    return sorted(hits)
def rootcap(s,h=10**12):
    t=isqrt(s.numerator*h*h//s.denominator)
    return Q(t,h),Q(t+int(t*t*s.denominator<s.numerator*h*h),h)
def extrema(rows,steps=48):
    ranks={'opposed':-1,'gap':-2,'G0':0,'G1':1,'G2':2}
    worst=min((t['grade'] for t in rows),key=ranks.get)
    out=dict(grade=worst)
    if worst not in ('gap','G1','G0'):return out
    cand=[]
    for i,t in enumerate(rows):
        if t['grade']!=worst:continue
        a=t['start'];b=t['end']
        if not t['ratio'] or (worst=='G0' and not positive(t['oriented_dot'],a,b)):
            return dict(grade=worst,max_status='angle_not_acute')
        p,q=t['ratio']
        if val(q,a)<0:p,q=scale(p,-1),scale(q,-1)
        assert positive(q,a,b)
        F=sub(mul(der(p),q),mul(p,der(q)))
        for x,y in sorted(set(isolate(F,a,b,steps)+[(a,a),(b,b)])):
            u=(x+y)/2;v=val(p,u)/val(q,u)
            r=max(bern(p,x,y));s=min(bern(q,x,y));assert s>0
            cand.append(dict(segment=i,box=[x,y],witness=u,sq=v,cap=r/s))
    best=max(cand,key=lambda z:z['sq']);cap=max(z['cap'] for z in cand)
    out.update(best=best,live=[r['box'] for r in cand if r['cap']>=best['sq']],
       upper2=cap,bracket=[rootcap(best['sq'])[0],rootcap(cap)[1]],
       unit={'gap':'mm','G0':'tan(normal_angle)','G1':'1/mm'}[worst],candidates=len(cand))
    return out
