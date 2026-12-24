"""Independent Voronoi clipping of the complete plate, plus a check of the archived radial field."""
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
import hashlib,json
if not __debug__:raise RuntimeError
def sq(a,b):return sum((s-t)**2 for s,t in zip(a,b))
def outside(p):
    x,y=p;return min((4*x-c)**2+(8*y-c)**2 for c in (4,12))>1
def cut(V,x,y):
    W=[]
    for p,q in zip(V,V[1:]+V[:1]):
        a=sq(p,x)-sq(p,y);b=sq(q,x)-sq(q,y)
        if a<=0:W.append(p)
        if a*b<0:W.append(tuple((a*v-b*u)/(a-b)for u,v in zip(p,q)))
    return W
def run():
    S=[(F(i,4),F(2+7*j,16))for j in range(5)for i in range(j%2,17,2)]
    assert len(S)==43 and all(outside(p) and (8*p[0])%1==0 and (16*p[1])%1==0 for p in S)
    R=F(0);cells=[];area=F(0)
    for x in S:
        V=[tuple(map(F,p))for p in [(0,0),(4,0),(4,2),(0,2)]]
        for y in S:
            if x!=y:V=cut(V,x,y)
        assert all(sq(p,x)<=sq(p,y)for p in V for y in S)
        area+=sum(a*d-b*c for (a,b),(c,d) in zip(V,V[1:]+V[:1]))/2
        R=max(R,max(sq(p,x)for p in V));cells.append([x,V])
    assert area==8 and R==F(4225,50176)<F(7,80)
    P=[(F(1+5*i,8),F(1+16*j,25))for i,j in product(range(7),range(4))]
    assert len(P)==28 and all(0<x<4 and 0<y<2 and outside((x,y))for x,y in P)
    assert min(sq(x,y)for x,y in combinations(P,2))==F(25,64)>F(31,50)**2
    q=Path('Peak42.json').read_bytes()
    assert hashlib.sha256(q).hexdigest()=='56074df1c609d1fafff9671584d82e57ae57c20bfddeac7d52f595be68cd3075'
    A=json.loads(q);Z=A['coef'];n=len(Z)-1;b=A['scale']
    assert n==4096 and 2*Z[0]==11*b and Z[-1]*5>22*b
    c=[n*(v-u) for u,v in zip(Z,Z[1:])]
    assert max(c)<=0 and all(abs(t)<=160*b for t in c)
    assert all(abs(2*v+4*i*(v-c[i-1]))<=320*b for i,v in enumerate(c))
    # Check the value at q=0.31^2 on [0,20]. Recurrence for weighted terms.
    den=200000;z=961;w=(den-z)**n;T=0
    for i,a in enumerate(Z):
        T+=w*a
        if i<n:w,h=divmod(w*z*(n-i),(den-z)*(i+1));assert not h
    assert w==z**n and 5*T<24*b*den**n
    assert all(sq(X,p)<=20 for X in product([0,4],[0,2]) for p in P)
    out=dict(area=area,r2=R,cells=cells,centers=P,outside_um_ceil=F((T*10**12+b*den**n-1)//(b*den**n),10**12))
    Path('Cover43.json').write_text(json.dumps(out,default=str,separators=(',',':')),encoding='utf8')
    print('Voronoi',area,R,len(S),'packing',len(P),out['outside_um_ceil'])
if __name__=='__main__':run()
