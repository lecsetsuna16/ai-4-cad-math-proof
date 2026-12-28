"""Closed conic arcs, directed certificates, and dyadic tree optimization."""
from Net50 import *
def arc(e,j,t):
    x,y,a,b=e
    u=(1-t*t)/(1+t*t);h=-2*t/(1+t*t)
    for _ in range(j):u,h=h,-u
    return (x+a*u,y+b*h)
def tangent(e,A,B):
    x,y,a,b=e
    c=((A[0]-x)/a,(A[1]-y)/b);d=((B[0]-x)/a,(B[1]-y)/b)
    z=add(c,d);w=1+dot(c,d)
    return (x+a*z[0]/w,y+b*z[1]/w)
def ratio(e,j,t,u):
    # compare c/arc-length to 199/200 in UV; never substitute a sag estimate.
    a=arc(e,j,t);b=arc(e,j,u);d=n2(sub(b,a))
    lo=sqrtq(d,False);hi=sqrtq(d)
    P=[a,b];N=1
    while N<=4096:
        low=high=F()
        for x,y in zip(P,P[1:]):
            v=tangent(e,x,y)
            low+=sqrtq(n2(sub(x,y)),False)
            high+=sqrtq(n2(sub(x,v)))+sqrtq(n2(sub(y,v)))
        if 200*lo>=199*high:return True,N
        if 200*hi<199*low:return False,N
        N*=2;P=[arc(e,j,t+(u-t)*i/N) for i in range(N+1)]
    raise ArithmeticError('arc length undecided')
def sag(e,A,B,G):
    # In the scaled XY plane. Both coordinates monotone on a single quadrant.
    a,b=e[2]*G[0],e[3]*G[1]
    x,y=[(p-e[i])*G[i] for i,p in enumerate(A)]
    r,s=[(p-e[i])*G[i] for i,p in enumerate(B)]
    c=(r-x)**2+(s-y)**2;h=(a*(s-y))**2+(b*(r-x))**2
    k=abs(x*s-y*r)
    low=(sqrtq(h,False)-k)/sqrtq(c)
    high=(sqrtq(h)-k)/sqrtq(c,False)
    return max(F(0),low),high
def limits(k,g,extra=False):
    if k=='R':
        return (F(32,7),F(5,2)),F(21,32),[(list(B),F('0.017'),F(0),F(0)) for B,P in blocks(g)]
    T=read('Tube')[k];G=(F(4),F(2))
    info=[]
    for i,(B,P) in enumerate(blocks(g)):
        r,u,v0=v(T['registered']['blocks'][i]['cap'])
        L=sqrtq((u/4000)**2+(v0/2000)**2)
        R=max(F(row['blocks'][i]['cap'][0]) for row in T['at_depth3']) if extra else F()
        info.append((list(B),L,R,F(0)))
    return G,1-max(z[1] for z in info),info
def window(B,A,C):
    return all(max(A[j],C[j])>=B[2*j] and min(A[j],C[j])<=B[2*j+1] for j in (0,1))
def local(info,A,B):
    L,R,X=zip(*(z[1:] for z in info if window(z[0],A,B)))
    return max(L),max(R),max(X)
def budget(l,J,R,X,k):
    # l in micrometres. No displacement-map residual if using an exact input.
    simple=R+(F(1001,1000)+J)*l
    if not R or k!='mixed':return simple
    return min(simple,sqrtq(R**2+F(1002,1000)*l*l+2*l*(X+F(45,1000)*R))+J*l)
def makeplan(k,g,limits,mode,tol=None,loss=F(0)):
    G,beta,info=limits
    j0,r0,x0=[max(w) for w in zip(*(s[1:] for s in info))]
    cells=[];passes=[];failed=[];nops=0
    @lru_cache(None)
    def node(i,j,code):
        nonlocal nops
        e=g['holes'][i];start=F(int(code or '0',2),2**len(code));end=start+F(1,2**len(code))
        A=arc(e,j,start);B=arc(e,j,end)
        lo,hi=sag(e,A,B,G)
        a,b=e[2]*G[0],e[3]*G[1];reach=min(a,b)**2/max(a,b)
        # A points-on-the-original-surface lower certificate, nominal grid itself is allowed.
        low=1000*beta*min(lo,reach)
        J,R,X=(j0,r0,x0) if mode=='global' else local(info,A,B)
        cap=budget(1000*hi,J,R,X,mode)
        if mode=='ratio':
            ok,n=ratio(e,j,start,end);nops+=n
        else:ok=(cap<=tol)
        return ok,low,cap,hi
    def visit(i,j,c):
        assert len(c)<20
        ok,low,cap,eta=node(i,j,c)
        if ok:
            passes.append((low,cap,eta));return '0'
        failed.append((low,cap))
        return '1'+visit(i,j,c+'0')+visit(i,j,c+'1')
    for i in range(len(g['holes'])):
        for j in range(4):cells.append(visit(i,j,''))
    def necessary(i,j,c):
        ok,low,_,_=node(i,j,c)
        if low<=tol+2*loss:return 1
        assert not ok
        return necessary(i,j,c+'0')+necessary(i,j,c+'1')
    minimum=sum(necessary(i,j,'') for i in range(len(g['holes'])) for j in range(4)) if tol else None
    cnt=sum(c.count('0') for c in cells)
    assert cnt==len(passes)
    r=dict(case=k,method=mode,tolerance=tol,n=cnt,lower_count=minimum,trees=cells,
        per_hole=[sum(c.count('0') for c in cells[i:i+4]) for i in range(0,len(cells),4)],
        chord_sag_mm=ceilq(max(t[2] for t in passes),12),
        geometry_lower_um=F(int(max(F(0),max(t[0] for t in passes)-loss)*10**9),10**9),
        total_upper_um=ceilq(max(r0,max(t[1] for t in passes))),arc_checks=nops)
    if tol:
        assert not failed or min(t[1] for t in failed)>tol
        assert r['total_upper_um']<=tol
    return r
def paths(g,r):
    def yieldleaf(c,j,p):
        x=next(c)
        if x=='0':
            l=1<<len(p);i=int(p or '0',2)
            yield j,F(i,l),F(i+1,l)
        else:
            yield from yieldleaf(c,j,p+'0')
            yield from yieldleaf(c,j,p+'1')
    for i,e in enumerate(g['holes']):
        h=[]
        for j,c in enumerate(r['trees'][4*i:4*i+4]):
            t=iter(c);h.extend(yieldleaf(t,j,''));assert next(t,None) is None
        yield e,h
def polygons(g,r):
    return [[arc(e,j,a) for j,a,_ in z] for e,z in paths(g,r)]
def bytesizes(g,r):
    p=polygons(g,r);n=len(g['holes'])
    assert sum(map(len,p))==r['n']
    # shared exact source and tolerance fields pre-agreed. Preorder one bit per node.
    bits=sum(len(c) for c in r['trees'])
    return [bits,(bits+7)//8,len(wire(p)),len(wire(r))]
