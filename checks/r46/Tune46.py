"""Optional floating point proposal only. Pass a local directory containing scipy if needed.
Final proof does not rely on this program or scipy."""
import sys
if len(sys.argv)>1:sys.path.insert(0,sys.argv[1])
import numpy as np
from scipy.optimize import linprog
from Rows45 import *
def allp(Z):
    return [(Z[0],Z[0])]+[(x,y)for i in (1,3,5)for x,y in [Z[i:i+2],Z[i:i+2][::-1]]]
def f(x,y):
    return [1.,x,y,x*x+y*y]+[a*b for a in [(1-x)**2,2*x*(1-x),x*x] for b in [(1-y)**2,2*y*(1-y),y*y]][1:-1]
def peak(r,z):
    def p(q):
        u,v=q
        return (1.99*z[0]-z[11])*u+(1.99*z[1]-z[12])*v-u*u-v*v+sum(x*y for x,y in zip(f(u,v)[4:],z[3:10]))
    x,y=r
    def loc(F):
        a,b,c=F(0),F(.5),F(1);d=2*(a-2*b+c);return min(1,max(0,(d+a-c)/(2*d)))
    for i in range(7):x=loc(lambda X:p((X,y)));y=loc(lambda Y:p((x,Y)))
    if (x-.25)**2+(y-.25)**2<1/256:
        from math import pi,sin,cos
        return max([(.25+cos(j*pi/96)/16,.25+sin(j*pi/96)/16)for j in range(192)],key=p)
    return x,y
def tune():
    z=[.3125,13/256,105/256,36/256,68/256,49/256,111/256]
    grid=[(i/16,j/16) for i in range(7)for j in range(max(i,4-i),10)if (i-4)**2+(j-4)**2>=1]
    best=0;step=.006;last=5;extra=[]
    for it in range(36):
        h=0.008 if it<4 else min(.022,max(.006,h+max(-.0005,min(.0005,-2*loss))))
        S=allp(z);R=problem([f(*q)for q in S],h+2*h*h/5,h*h/5)
        cuts={}
        def point(q):
            lam,y=simplex(R,obj(f(*q),.01),7)
            y=y+[1.]
            val=sum(a*b for a,b in zip(obj(f(*q),.01),y))
            if val<-.0007:return val,y
            w=tuple(round(t,8)for t in y)
            if w in cuts and val<=cuts[w][0]:return val,y
            def obs(t):return sum(g*sum(b*d for b,d in zip(obj(f(*p),0),y)) for g,p in zip(lam,allp(t)))
            g=[(obs([a-1e-6*(i==j)for i,a in enumerate(z)])-obs([a+1e-6*(i==j)for i,a in enumerate(z)]))/2e-6 for j in range(7)]
            cuts[w]=(val,g,q)
            return val,y
        for q in grid+extra:
            val,y=point(q)
            if val>-.0007:
                for i in range(3):
                    u=peak(q,y)
                    if abs(u[0]-q[0])+abs(u[1]-q[1])<1e-8:break
                    q=u;val,y=point(q)
        loss=max(cuts.values())[0]
        if loss>last+.000005:step*=.65
        last=loss
        extra=[q for v,g,q in list(cuts.values()) if v>-.00012]
        r=linprog([0.]*7+[1.],[g+[-1]for v,g,q in cuts.values()],[-v for v,g,q in cuts.values()],bounds=[(-step,step)]*7+[(None,None)],method='highs')
        if it%4==0 or it>30:print(it,h*1000,loss*1000,r.fun*1000,z,flush=True)
        z=[v+k for v,k in zip(z,r.x[:7])]
if __name__=='__main__':tune()
