"""Compile public control-law and trim catalogs. No labels or future replies."""
from Surface49 import *
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def knots(xs):return [0]*3+list(map(F,xs))+[1]*3
def abscissa(K):return [(F(a+b,2),a*b) for a,b in zip(K[1:-2],K[2:-1])]
def base():
    return [[2*i,j,F(i*j,50),(1,F(3,4),1)[i]*(1,F(5,4),1)[j]] for i,j in product(range(3),repeat=2)]
def flat(g,net,o,h,opt=None,K=None,degree=None,ref=None):
    return dict(deg=degree or [2,2],knots=K or [knots([])]*2,refDeg=degree or [2,2],
        refKnots=K or [knots([])]*2,ref=ref or base(),prefix=[],fields=[],
        trim=dict(ccw=o,cw=h,option=opt),terms={'0':homogeneous(net)})
square=[(0,0),(1,0),(1,1),(0,1)]
def interior(x,y,z,r=0):
    a=base()
    for k,p in enumerate(a):
        for i,j in enumerate((x,y,z) if k==4 else (0,0,3)):p[i]+=F(j,1000)
    h=[(F(1,4),F(1,4),F(1,16),F(1,16)),(F(3,4),F(1,2),F(1,12),F(1,12))]
    if r:h.append((F(1,2),F(1,2),r,r))
    return flat({},a,square,h)
def reference():
    return [[4*i,2*j,F(2*i*j,25),1] for i,j in product(range(2),repeat=2)]
def build(axes,family,fields,pref,O,H,option):
    K=list(map(knots,axes))
    # Reproduce all monomials 1,t,t^2 by their actual B-spline coefficients.
    def net(*p):
        poles=[]
        A,B,C,bump=family(*p)
        for i,(u,u2) in enumerate(abscissa(K[0])):
            for j,(v,v2) in enumerate(abscissa(K[1])):
                w=1+A*u+B*v+C*u*v
                h=(4000*(u+A*u2+B*u*v+C*u2*v),
                   2000*(v+A*u*v+B*v2+C*u*v2),
                   80*(u*v+A*u2*v+B*u*v2+C*u2*v2)+3*w)
                a=bump.get((i,j),(0,0,0))
                poles.append([F(x+y,1000*w) for x,y in zip(h,a)]+[w])
        return poles
    return dict(deg=[2,2],knots=K,refDeg=[1,1],refKnots=[[0,0,1,1]]*2,ref=reference(),
      prefix=pref,fields=fields,trim=dict(ccw=O,cw=H,option=option),terms=law(net,len(fields)))

def calibration():
    spec=json.loads((ROOT/'calibration/public_scheme.json').read_text())
    T=spec['topo']
    def law0(a,b,x,y,z):
        return a,b,a*b,{(1,1):(2+x,F(3,2)+y,F(35,8)+z)}
    return build([[F(1,3)],[F(1,2)]],law0,spec['driver_order'],spec['prefix'],
      list(map(vec,T['outer_polygon'])),[vec(T['hole_ellipse_cx_cy_rx_ry'])],vec(T['candidate_hole']))

def fixed(g,x):
    return dict(g,fields=[],prefix=[],terms={'0':homogeneous(actual(g,x))})

def transpose(g):
    # swap the chart and all indexing. Physical coordinate components do NOT swap.
    z=dict(g)
    def T(q):return [(b,a) for a,b in reversed(q)]
    def E(e):return (e[1],e[0],e[3],e[2])
    r=g['trim'];z['trim']=dict(ccw=T(r['ccw']),cw=list(map(E,r['cw'])),option=E(r['option']) if r['option'] else None)
    for t in ('deg','knots','refDeg','refKnots'):z[t]=g[t][::-1]
    def perm(n,kn,d):
        a,b=[len(k)-i-1 for k,i in zip(g[kn],g[d])]
        return [n[b*i+j] for j in range(b) for i in range(a)]
    z['ref']=perm(g['ref'],'refKnots','refDeg')
    z['terms']={m:perm(n,'knots','deg') for m,n in g['terms'].items()}
    return z
