"""Parametric test fixture. No target intersection or optimum is supplied to the cover search."""
from pathlib import Path
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'input'))
from Shell51 import net,curve,line,lift,use,polyedge,wire
a=F(1,2);b=F(7,8);radii={'inner':a,'outer':b}
def width(r):return (r*r-F(9,64))/2
def warp(x,y,z):
    X=z+y*y/2
    return X,y,-x+X*X/4
def polar(j,t,r):
    x=r*(1-t*t)/(1+t*t);y=r*2*t/(1+t*t)
    for _ in range(j%4):x,y=-y,x
    return x,y
def address(sign,x,y):
    if sign==1:return (1+x)/(3-x),(1+y)/2
    return (1+x)/2,2*(1+y)/(3+y)
def domain(sign,u,v):
    if sign==1:return (3*u-1)/(1+u),2*v-1
    return 2*u-1,(3*v-2)/(2-v)
def cap(sign):
    def fun(u,v):
        x,y=domain(sign,u,v)
        w=(1+u if sign>0 else 2-v)**4*(1+u*v/4)
        return lift(warp(x,y,sign*(x*x+y*y-F(9,64))/2),w)
    return net(7,5,fun,sense=sign)
def pc(sign,j,r):
    def fun(t):
        x,y=polar(j,t,r)
        return lift(address(sign,x,y),(1+t*t)**2*(3-x if sign>0 else 3+y))
    return curve(4,fun)
def loops(sign,ri=a):
    out=[]
    for name,r,side in [('outer',b,sign),('inner',ri,-sign)]:
        k='north' if sign==1 else 'south'
        out.append([use(name+k+str(j),side,pc(sign,j,r)) for j in (range(4) if side==1 else range(3,-1,-1))])
    return out
def build():
    V={};E={};T={}
    for sign,k in ((1,'north'),(-1,'south')):
        T[k]=cap(sign);T[k]['loops']=loops(sign)
        for name,r in radii.items():
            l=name+k
            for j in range(4):
                def path(t):return warp(*polar(j,t,r),sign*width(r))
                V[l+str(j)]=path(F(0))
                E[l+str(j)]=polyedge(l+str(j),l+str((j+1)%4),
                    curve(8,lambda t:lift(path(t),(1+t*t)**4)),'fold')
    for name,r in radii.items():
        def wall(u,v):
            j=min(3,int(4*u));s=4*u-j
            x,y=polar(j,s,r)
            return lift(warp(x,y,(2*v-1)*width(r)),(1+s*s)**4*(1-F(15,16)*s))
        sign=1 if name=='outer' else -1
        z=T[name]=net(9,2,wall,[F(i,4) for i in range(5)],sense=sign,period=True)
        K=name+'seam'
        E[K]=polyedge(name+'south0',name+'north0',curve(2,lambda t:lift(warp(r,F(0),(2*t-1)*width(r)))),'smooth')
        def arcs(k,y):
            return [use(name+k+str(j),1 if not y else -1,
               line((F(j,4),y),(F(j+1,4),y))) for j in (range(4) if not y else range(3,-1,-1))]
        L=arcs('south',0)+[use(K,1,line((1,0),(1,1)))]+arcs('north',1)+[use(K,-1,line((0,0),(0,1)))]
        if sign<0:L=[dict(h,sign=-h['sign']) for h in L[::-1]]
        z['loops']=[L]
    return dict(unit='mm',edges=E,vertices=V,faces=T,orientation='outward',
        knots='C0 Bezier span concatenation, U-last alias on cyclic walls; row-major, v fastest',
        trim=dict(outer=b,inner=a),reference='original UV unchanged')
def controls():
    def ramp(u):return 2*u/(1+u)
    def turn(u,v):return lift((ramp(u),v*(1-4*v),v*(v-F(1,2))),1+u)
    def cross(u,v):
        x=ramp(u)
        return lift((x*(1-x),v,(x-F(1,4))*(x-F(3,4))*(x-F(1,2))),(1+u)**3)
    return dict(A=net(1,1,lambda u,v:lift((u,-v,0)),sense=-1),B=net(1,2,turn),
              self_cross=net(3,1,cross),line=line((0,0,0),(1,0,0)),
              left_pc=line((0,0),(1,0)),right_pc=curve(1,lambda t:lift((t/(2-t),0),2-t)),
              only_trim_change={'inner':F(1,4),'north':loops(1,F(1,4)),'south':loops(-1,F(1,4))})
if __name__=='__main__':
    g=build();print(len(wire(g)),len(g['edges']),[(k,len(t['H']),min(z[-1] for z in t['H'])) for k,t in g['faces'].items()])
