"""Construct a finite rational B-Rep in millimetres. Source curves, charts and uses are distinct."""
from fractions import Fraction as Q
from itertools import product
from math import comb
from functools import lru_cache
import json
def wire(x):return json.dumps(x,ensure_ascii=False,default=str,separators=(',',':'),sort_keys=True).encode()
def V(x):return tuple(map(Q,x))
def lift(p,w=1):return tuple(Q(x)*w for x in p)+(Q(w),)
def B(n,t):return [comb(n,i)*t**i*(1-t)**(n-i) for i in range(n+1)]
@lru_cache(None)
def inv(n):
    if n==0:return [[Q(1)]]
    L=[B(n,Q(i,n))+[Q(j==i) for j in range(n+1)] for i in range(n+1)]
    for k in range(n+1):
        x=L[k][k];L[k]=[a/x for a in L[k]]
        for i in range(n+1):
            y=L[i][k]
            if i!=k and y:L[i]=[a-y*b for a,b in zip(L[i],L[k])]
    return [h[n+1:] for h in L]
def recover(Z):
    return [tuple(sum(t*a for t,a in zip(v,col)) for col in zip(*Z)) for v in inv(len(Z)-1)]
def net(p,q,fun,U=(0,1),W=(0,1),sense=1,period=False):
    U=V(U);W=V(W)
    n=p*(len(U)-1)+1-int(period);m=q*(len(W)-1)+1
    H=[None]*(n*m)
    for i,(a,b) in enumerate(zip(U,U[1:])):
        for j,(c,d) in enumerate(zip(W,W[1:])):
            values=[[fun(a+(b-a)*Q(h,p),c+(d-c)*Q(k,q)) for k in range(q+1)] for h in range(p+1)]
            cols=[recover(x) for x in zip(*(recover(t) for t in values))]
            for h,k in product(range(p+1),range(q+1)):
                idx=((p*i+h)%n)*m+j*q+k
                v=cols[k][h]
                assert v[-1]>0 and H[idx] in (None,v)
                H[idx]=v
    return dict(deg=[p,q],breaks=[U,W],H=H,sense=sense,periodic_u=period,loops=[])
def curve(n,fun,breaks=(0,1)):
    K=V(breaks);P=[]
    for a,b in zip(K,K[1:]):
        q=recover([fun(a+(b-a)*Q(j,n)) for j in range(n+1)])
        assert min(v[-1] for v in q)>0 and (not P or P[-1]==q[0])
        P+=q[int(bool(P)):]
    return dict(deg=n,breaks=K,H=P)
def line(a,b):return curve(1,lambda u:lift([x+(y-x)*u for x,y in zip(a,b)]))
def use(key,sign,pc):return dict(edge=key,sign=sign,pc=pc)
def polyedge(a,b,c,intent):return dict(ends=[a,b],space=c,intent=intent)
P=[(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0)]
D=[(1,0),(0,1),(-1,0),(0,-1)]
base=lambda x,y:1+x*x/10+y*y/20
def pulse(x):
    if x<=Q(1,2):return Q()
    t=2*x-1
    return Q(7**7,3**3*4**4)*t**3*(1-t)**4
def band(t,k):
    return (1-t)**3*(1+3*t+6*t*t if k==0 else t*(1+3*t) if k==1 else t*t/2)
def roof(x,y,fields,side):
    return base(x,y)+pulse(x)*sum(a*band(side*y,k)*side**k for k,a in enumerate(fields))
def circ(j,t):
    u,v=D[j%4];p,q=D[(j+1)%4]
    X=(1-t*t)/(1+t*t);Y=2*t/(1+t*t)
    return Q(-1,2)+(X*u+Y*p)/4,Q(-1,2)+(X*v+Y*q)/4
def ring(U):
    i=min(int(4*U),3);t=4*U-i
    x,y=circ(i,t)
    return x,y,((1-t/2)*(1+t*t))**2
def defaultfields():return dict(N=V([0,0,0]),S=V([0,0,0]),edge=Q(0))
def make(fields=None,pierce=False):
    if fields is None:fields=defaultfields()
    faces={};edges={};verts={}
    def e(k,a,b,c,intent='fold'):edges[k]=polyedge(a,b,c,intent)
    def path(i,t):
        return tuple(a+t*(b-a) for a,b in zip(P[i%8],P[(i+1)%8]))
    def rt(i):return 'rad'+str(i%8)
    def bt(i):return 'base'+str(i%8)
    def tp(i):return 'upper'+str(i%8)
    def vt(i):return 'post'+str(i%8)
    def hole(i,z):return ('rim' if z else 'sill')+str(i%4)
    def a(i,z):return ('A' if z else 'B')+str(i%8)
    def h(i,z):return ('R' if z else 'S')+str(i%4)
    for i in range(8):
        x,y=V(P[i])
        verts[a(i,1)]=(x,y,base(x,y));verts[a(i,0)]=(x,y,Q(0))
    verts['C']=V((0,0,1))
    for i in range(8):
        e(bt(i),a(i,0),a(i+1,0),line(verts[a(i,0)],verts[a(i+1,0)]))
        def upper(t):
            x,y=path(i,t)
            return lift((x,y,base(x,y)))
        e(tp(i),a(i,1),a(i+1,1),curve(2,upper))
        e(vt(i),a(i,0),a(i,1),line(verts[a(i,0)],verts[a(i,1)]),'smooth' if i%2 else 'fold')
        if i%2:
            def radial(t):
                x,y=(t*v for v in P[i])
                return lift((x,y,base(x,y)+fields['edge']*pulse(x)))
            e(rt(i),'C',a(i,1),curve(7 if i==3 else 2,radial,
                    (0,Q(1,2),1) if i==3 else (0,1)),'smooth')
        def side(t,v):
            x,y=path(i,t);return lift((x,y,v*base(x,y)))
        wall=net(2,1,side)
        wall['loops']=[[use(bt(i),1,line((0,0),(1,0))),
            use(vt(i+1),1,line((1,0),(1,1))),use(tp(i),-1,line((0,1),(1,1))),
            use(vt(i),-1,line((0,0),(0,1)))]]
        faces['wall'+str(i)]=wall
    for i in range(4):
        x,y=circ(i,Q(0))
        for top in (0,1):
            verts[h(i,top)]=(x,y,base(x,y) if top else Q(0))
            def rail(t):
                x,y=circ(i,t);return lift((x,y,base(x,y) if top else 0),(1+t*t)**(1+top))
            e(hole(i,top),h(i,top),h(i+1,top),curve(2+2*top,rail))
    e('seam',h(0,0),h(0,1),line(verts[h(0,0)],verts[h(0,1)]),'smooth')
    def ringpc(i,top):
        def p(t):
            x,y=circ(i,t)
            return lift(((x+1)/(2-top),(y+1)/(2-top)),1+t*t)
        return curve(2,p)
    for name,i in [('SW',7),('SE',1),('NE',3),('NW',5)]:
        west='W' in name;north='N' in name
        def top(u,w):
            x=u-1 if west else (2*u/(1+u) if north else u)
            y=w if north else w-1
            Z=base(x,y) if west else roof(x,y,fields[name[0]],1 if north else -1)
            return lift((x,y,Z),(1+u)**7 if name=='NE' else Q(1))
        face=net(2,2,top) if west else net(7,5,top,[0,Q(1,3),Q(2,3),1] if north else [0,Q(1,4),Q(1,2),1])
        def pc(Fn):
            def func(t):
                x,y=Fn(t);u=x+1 if west else x/(2-x) if north else x
                return lift((u,y if north else y+1),2-x if name=='NE' else Q(1))
            return curve(1,func)
        def rpc(j):
            return pc(lambda t:(t*P[j%8][0],t*P[j%8][1]))
        face['loops']=[[use(rt(i),1,rpc(i)),use(tp(i),1,pc(lambda t:path(i,t))),
          use(tp(i+1),1,pc(lambda t:path(i+1,t))),use(rt(i+2),-1,rpc(i+2))]]
        if name=='SW':face['loops'].append([use(hole(j,1),-1,ringpc(j,1)) for j in [3,2,1,0]])
        faces[name]=face
    def lower(u,w):
        x=2*u-1;y=2*w-1
        z=base(Q(1,2),Q(1,2))*(16*x*(1-x)*y*(1-y))**3 if pierce and x>0 and y>0 else 0
        return lift((x,y,z))
    bottom=net(6,6,lower,[0,Q(1,2),1],[0,Q(1,2),1],-1) if pierce else net(1,1,lower,sense=-1)
    bottom['loops']=[[use(bt(j),-1,curve(1,lambda t:lift([(x+1)/2 for x in path(j,t)]))) for j in reversed(range(8))],
           [use(hole(j,0),1,ringpc(j,0)) for j in range(4)]]
    faces['floor']=bottom
    def bore(u,w):
        x,y,z=ring(u);return lift((x,y,w*base(x,y)),z)
    boreface=net(6,1,bore,[0,Q(1,4),Q(1,2),Q(3,4),1],sense=-1,period=True)
    def piece(j,z):return line((Q(j,4),z),(Q(j+1,4),z))
    boreface['loops']=[[use('seam',1,line((0,0),(0,1)))]+[
       use(hole(j,1),1,piece(j,1)) for j in range(4)]+[use('seam',-1,line((1,0),(1,1)))]+[
       use(hole(j,0),-1,piece(j,0)) for j in reversed(range(4))]]
    faces['bore']=boreface
    return dict(unit='mm',knots='Bezier spans; interior multiplicity=degree; periodic U aliases last to first',
        vertices=verts,edges=edges,faces=faces,orientation='outward')
def narrow(k,width=Q(1,100),height=Q(1,10000)):
    def upper(r,t):
        x=2*r/(1+r)
        f=432*x*x*(x-Q(1,2))**2*(1-x)**2
        return lift((x,width*t,height*f*(4*t*(1-t))**k),(1+r)**6)
    a=net(1,1,lambda u,v:lift((u,-width*v,0)),sense=-1)
    b=net(6,2*k,upper)
    return dict(faces={'A':a,'B':b},space=line((0,0,0),(1,0,0)),
             uses=[use('E',-1,line((0,0),(1,0))),use('E',1,curve(1,lambda s:lift((s/(2-s),0),2-s)))])
