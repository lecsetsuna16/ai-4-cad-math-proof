"""Two clamped rational faces, a nonconic knot-crossing trim, and one directed seam."""
from Net50 import *
def f(t):return F(1,2)+t*(1-t)*(1+2*t)/(4+2*t)
def z(x,y):return x*(1-x)/25+3*y/100
def A(t,y):return (t,y,z(t,y))
def B(r,y):
    t=2*r/(1+r)
    return (t,y,z(t,y)+(y-f(t))/5)
def left(t):return t,f(t)
def right(t):return t/(2-t),f(t)
def edge(t):return A(t,f(t))
def blk(n,t):return [comb(n,i)*t**i*(1-t)**(n-i) for i in range(n+1)]
def collocate(n,fun,w):
    Z=[]
    for i in range(n+1):
        t=F(i,n);Z.append(blk(n,t)+list(scale(w(t),(*fun(t),1))))
    for j in range(n+1):
        h=Z[j][j];assert h
        Z[j]=[x/h for x in Z[j]]
        for k in range(n+1):
            if k!=j:Z[k]=list(sub(Z[k],scale(Z[k][j],Z[j])))
    H=[tuple(a[n+1:]) for a in Z];assert all(a[-1]>0 for a in H)
    return H
def example():
    def face(Fn,p,D):
        U=(F(0),)*(p+1)+(F(1),)*(p+1)
        H=[]
        for y in [F(0),F(1)]:
            a=collocate(p,lambda t:Fn(t,y),D)
            h,k=insert(a,U,p,F(1,2));H.append(h)
        return dict(degrees=[p,1],knots=[k,(F(0),F(0),F(1),F(1))],
                    points=[a for t in zip(*H) for a in t],outer=[],holes=[])
    return dict(
        A=face(A,2,lambda t:F(1)),B=face(B,3,lambda t:(1+t)**2*(2+4*t)),
        edge=collocate(3,edge,lambda t:4+2*t),
        pcA=collocate(3,left,lambda t:4+2*t),
        pcB=collocate(4,right,lambda t:(4+2*t)*(2-t)),
        registration='x=t',knots_t=[0,F(1,2),F(2,3),1],
        vertices=[[i,f(F(i))] for i in (0,1)],
        loops={'A':[[0,0],[1,0],[1,F(1,2)],'E-', [0,F(1,2)],[0,0]],
               'B':[[0,F(1,2)],'E+', [1,F(1,2)],[1,1],[0,1],[0,F(1,2)]]})
def chordnet(H):
    d=len(H);out=[]
    for i in range(d+1):
        r=[F(0)]*(len(H[0])-1);w=0
        for j,a,k in ((i,d-i,0),(i-1,i,-1)):
            if a:
                r=add(r,scale(a,sub(H[j][:-1],scale(H[j][-1],dehom(H[k])))))
                w+=a*H[j][-1]
        out.append((*r,w))
    return out
def half(H):
    L=[];R=[]
    while H:
        L.append(H[0]);R.append(H[-1])
        H=[scale(F(1,2),add(a,b)) for a,b in zip(H,H[1:])]
    return L,R[::-1]
def length_test(H):
    # Positive rational Bézier length is at most the Euclidean control polygon length.
    d=n2(sub(dehom(H[0]),dehom(H[-1])))
    nodes=[H]
    for i in range(11):
        lo=sum(sqrtq(n2(sub(dehom(a[0]),dehom(a[-1]))),False) for a in nodes)
        hi=sum(sqrtq(n2(sub(dehom(b),dehom(c)))) for a in nodes for b,c in zip(a,a[1:]))
        if 200*sqrtq(d,False)>=199*hi:return True,i
        if 200*sqrtq(d)<199*lo:return False,i
        nodes=[v for h in nodes for v in half(h)]
    raise ArithmeticError('ratio unresolved')
def sqcap(H):return max(n2(dehom(a)) for a in H)
def midpoint(H):
    n=len(H)-1
    return n2(dehom(combine(blk(n,F(1,2)),H)))
def part(i,l,r):
    f0,den,n=[(edge,lambda t:4+2*t,3),(left,lambda t:4+2*t,3),(right,lambda t:(4+2*t)*(2-t),4)][i]
    return collocate(n,lambda x:f0(l+x*(r-l)),lambda x:den(l+x*(r-l)))
def seamplan(tol=None):
    cut=[F(0),F(1,2),F(2,3),F(1)]
    P=[];leaves=[];tests=[]
    def go(l,r):
        t=(l+r)/2
        H=chordnet(part(0,l,r))
        if tol is None:
            sel=all(length_test(part(i,l,r))[0] for i in [1,2])
            hi=max(sqcap(v) for L in half(H) for v in half(L))
            if not sel:return '1'+go(l,t)+go(t,r)
            depth=2
        else:
            T=(tol/1000)**2;Z=[H];depth=0
            while max(map(sqcap,Z))>T:
                for v,a in enumerate(Z):
                    if midpoint(a)>T:
                        tests.append([l,r,l+(r-l)*F(2*v+1,2*len(Z))])
                        return '1'+go(l,t)+go(t,r)
                depth+=1;assert depth<=10
                Z=[b for a in Z for b in half(a)]
            hi=max(map(sqcap,Z))
        P.append([l,edge(l)])
        leaves.append([l,r,depth,hi,midpoint(H)])
        return '0'
    trees=[go(l,r) for l,r in zip(cut,cut[1:])]
    P.append([F(1),edge(F(1))])
    return dict(tol=tol,trees=trees,count=len(leaves),leaves=leaves,must_split=tests,
                upper_um=ceilq(1000*sqrtq(max(v[3] for v in leaves))),
                lower_um=F(int(10**12*sqrtq(max(v[4] for v in leaves),False)),10**9),
                bytes_polyline=len(wire(P)),bytes_mask=(sum(map(len,trees))+7)//8)
def mismatched():
    t=F(1,4);r=t/(2-t)
    a=A(t,(f(F(0))+f(F(1,2)))/2)
    b=B(r,f(F(0))+(f(F(1,2))-f(F(0)))*3*r)
    x,y=left(t);s,v=right(t)
    assert A(x,y)==B(s,v)==edge(t)
    assert a[0]==b[0] and a!=b
    return dict(t=t,r=r,a=a,b=b,delta_um=scale(1000,sub(a,b)),norm2_um=n2(sub(a,b))*10**6)
