"""Exact rational Bezier algebra. Scalar polynomials are Bernstein coefficient tuples."""
from math import comb,isqrt
from fractions import Fraction as Q
from itertools import product
from functools import lru_cache
def V(t):return tuple(map(Q,t))
def at(x,t):
    while len(x)>1:x=tuple(a+t*(b-a) for a,b in zip(x,x[1:]))
    return x[0]
def split(x,t=Q(1,2)):
    a=[];b=[]
    while x:
        a.append(x[0]);b.append(x[-1])
        x=tuple(u+t*(v-u) for u,v in zip(x,x[1:]))
    return tuple(a),tuple(b[::-1])
def restrict(x,a,b):
    if a==b:return (at(x,a),)*len(x)
    if a==1:return restrict(x[::-1],0,1-b)
    if a:x=split(x,a)[1]
    return x if b==1 else split(x,(b-a)/(1-a))[0]
def derivative(x):return tuple((b-a)*(len(x)-1) for a,b in zip(x,x[1:]))
def elevate(x,n):
    while len(x)<=n:
        m=len(x)
        x=(x[0],)+tuple((x[i-1]*i+x[i]*(m-i))/m for i in range(1,m))+(x[-1],)
    return x
def product1(x,y):
    a,b=len(x)-1,len(y)-1
    z=[Q(0)]*(a+b+1)
    for i,v in enumerate(x):
        if v:
            c=v*comb(a,i)
            for j,w in enumerate(y):z[i+j]+=c*w*comb(b,j)
    return tuple(x/comb(a+b,i) for i,x in enumerate(z))
def powers(x,n):
    Z=[(Q(1),)]
    for i in range(n):Z.append(product1(Z[-1],x))
    return Z
def basis(x,n):
    A=powers(x,n);B=powers(tuple(1-h for h in x),n)
    return [tuple(comb(n,i)*u for u in product1(A[i],B[n-i])) for i in range(n+1)]
def compose(C,x):
    A=basis(x,len(C)-1)
    return tuple(tuple(sum(a*b for a,b in zip(col,v)) for v in zip(*A)) for col in zip(*C))
def vs(a,b):
    n=max(len(a[0]),len(b[0]))-1
    return tuple(tuple(m-n for m,n in zip(elevate(x,n),elevate(y,n))) for x,y in zip(a,b))
def piece(C,a,b):return tuple(restrict(v,a,b) for v in C)
def cubic(v):
    a,b,c,d=v
    return (a,(18*b-9*c-5*a+2*d)/6,(18*c-9*b-5*d+2*a)/6,d)
def mag(x):return sum(t*t for t in x)
def hull2(P):return max(mag(h) for h in zip(*P))
def upper_um(q):
    a=q.numerator*10**18;b=q.denominator;n=isqrt(a//b)
    return Q(n+(b*n*n<a),10**6)
def lower_um(q):
    return Q(isqrt(q.numerator*10**18//q.denominator),10**6)
def strict(a,n=12):
    if min(a)>0:return True
    if a[0]<=0 or a[-1]<=0 or n==0:return False
    return all(strict(p,n-1) for p in split(a))
def point(P,t):return tuple(at(v,t) for v in P)
def unit(t,a,b):return (t-a)/(b-a)
def search(C,t):
    return next((z for z in C if z[0]<=t<=z[1]))
def certify(E,rails,plan,max_depth=14,width=Q(1,500)):
    """Verify native scalar pcurves (two iso rails). Closed knots. No fitter or source access.
    E and rails are (start,end,xyz Bernstein points). plan is (l,r,scalar coefficients per side).
    Joints are shared. Every branch in the certificate bounds a whole continuous interval.
    """
    assert E[0][0]==plan[0][0] and E[-1][1]==plan[-1][1]
    for C in [E]+rails:
        assert all(a<b for a,b,h in C)
        assert all(a[1]==b[0] and a[2][-1]==b[2][0] for a,b in zip(C,C[1:]))
    for row,nxt in zip(plan,plan[1:]):
        assert row[1]==nxt[0] and all(a[-1]==b[0] for a,b in zip(row[2:],nxt[2:]))
    assert all(H[0][0]<=x<=H[-1][1] for R in plan for H,v in zip(rails,R[2:]) for x in v)
    sig=[1 if b[-1]>a[0] else -1 for a,b in zip(plan[0][2:],plan[-1][2:])]
    forward=[all(strict(tuple(s*x for x in derivative(row[2+i]))) for row in plan) for i,s in enumerate(sig)]
    if not all(forward):return dict(forward=forward,status='need-derivative-or-refit')
    T=tuple(b-a for a,b in zip(E[0][2][0],E[-1][2][-1]))
    def direction(C,s,left,right):
        return all(strict(derivative(tuple(s*sum(a*b for a,b in zip(t,T)) for t in p))) for l,r,p in C if r>left and l<right)
    direct=[direction(E,1,E[0][0],E[-1][1])]+[direction(C,s,*sorted([plan[0][2+i][0],plan[-1][2+i][-1]])) for i,(C,s) in enumerate(zip(rails,sig))]
    low=[Q(0)]*3;hi=[Q(0)]*3;atlow=[None]*3;leaves=0;depth=0;loose=0
    def update(z,s):
        for i,(a,b) in enumerate([(0,1),(0,2),(1,2)]):
            v=mag(tuple(x-y for x,y in zip(z[a],z[b])))
            if v>low[i]:low[i]=v;atlow[i]=s
    for start,end,A,B in plan:
        assert start<end
        spans=sorted({start,end}|{l for l,r,h in E if start<l<end})
        for l,r in zip(spans,spans[1:]):
            P,Q0=[restrict(cur,unit(l,start,end),unit(r,start,end)) for cur in [A,B]]
            x,y,e=search(E,(l+r)/2)
            Z=piece(tuple(zip(*e)),unit(l,x,y),unit(r,x,y))
            A0,B0=[[(a,b,compose(h,tuple(unit(t,a,b) for t in C))) for a,b,h in R
                    if a<=max(C[0],C[-1]) and b>=min(C[0],C[-1])] for C,R in zip([P,Q0],rails)]
            def go(P,Q0,Z,A0,B0,l,r,d):
                nonlocal leaves,depth,loose
                assert A0 and B0
                mid=(l+r)/2
                for s,t in [(l,Q(0)),(mid,Q(1,2)),(r,Q(1))]:
                    vv=[point(Z,t)]+[point(search(J,at(C,t))[2],t) for J,C in [(A0,P),(B0,Q0)]]
                    update(vv,s)
                bounds=[max(hull2(vs(Z,h)) for _,_,h in J) for J in (A0,B0)]
                bounds.append(max(hull2(vs(g,h)) for _,_,g in A0 for _,_,h in B0))
                if all(upper_um(u)<=lower_um(v)+width for u,v in zip(bounds,low)) or d>=max_depth:
                    leaves+=1;depth=max(d,depth)
                    if d>=max_depth:loose+=1
                    hi[:]=map(max,zip(hi,bounds));return
                for i,t in enumerate([(l,mid),(mid,r)]):
                    J,K=split(P)[i],split(Q0)[i]
                    S=lambda H:tuple(split(w)[i] for w in H)
                    def H(a,v):
                        return [(x,y,S(g)) for x,y,g in a if x<=max(v[0],v[-1]) and y>=min(v[0],v[-1])]
                    go(J,K,S(Z),H(A0,J),H(B0,K),*t,d+1)
            go(P,Q0,Z,A0,B0,l,r,0)
    assert all(a<=b for a,b in zip(low,hi))
    return dict(status='continuous-bound',forward=forward,direct=direct,lower=list(map(lower_um,low)),upper=list(map(upper_um,hi)),
        witness=atlow,leaves=leaves,depth=depth,cap_hits=loose)
