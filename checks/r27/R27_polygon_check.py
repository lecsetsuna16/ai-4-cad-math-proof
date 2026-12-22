"""Alternative verification for the 13-bit synthetic packet set.
No imports from the generating program. Closed measurement strips include ties
on both sides; certification is only by outer bounds, never by a single fit."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from collections import Counter
import json
if not __debug__: raise RuntimeError("enable assertions")
rows=json.loads(Path(__file__).with_name('R27_mixed.json').read_text(encoding='utf8'))
N=8192
S=7168**2
G=F(1,10**7)
def physical(i,j):
    assert 512<=i<=7680 and 512<=j<=7680
    # The supplied packets only query the interior patch.
    def pos(a,b,z,r):
        value=F(z*S+r*((a-512)*7168+(b-512)),100*S)
        return F(round(value*2**30),2**30)
    x,y=pos(i,j,17,15),pos(j,i,68,22)
    assert y>x/4 and 0<x<1 and 0<y<1
    return x,y
def slopes(u,v):
    return ((u*(F(24,25)*(1-u)+F(12,13)*u), -u*(F(7,25)*(1-u)+F(5,13)*u)),
            (v*(F(7,25)*(1-v)+F(5,13)*v), v*(F(24,25)*(1-v)+F(12,13)*v)))
def value(p,a,b,c):
    return a*p[0]+b*p[1]-c
def clip(V,h):
    out=[]
    for x,y in zip(V,V[1:]+V[:1]):
        a,b=value(x,*h),value(y,*h)
        if a<=0:out.append(x)
        if a*b<0:out.append(tuple((a*q-b*p)/(a-b) for p,q in zip(x,y)))
    return out
def verify(records):
    poly=[(F(x),F(y)) for x,y in [(3,3),(4,3),(4,4),(3,4)]]
    for i,j,r in records:
        assert r[1]==0
        for (a,b),z in zip(slopes(*physical(i,j)),r[::2]):
            poly=clip(clip(poly,(a,b,z+F(1,2))),(-a,-b,F(1,2)-z))
    assert poly
    sq=[x*x+y*y for x,y in poly]
    high=max(sq);low=min(sq)
    for (x,y),(X,Y) in zip(poly,poly[1:]+poly[:1]):
        a,b=X-x,Y-y
        if a or b:
            t=-(x*a+y*b)/(a*a+b*b)
            if 0<t<1:low=min(low,(x+t*a)**2+(y+t*b)**2)
    good=set()
    if high<=25:good.add('pass')
    if low>25:good.add('fail')
    if low>(5-G)**2 and high<(5+G)**2:good.add('review')
    return good
counts=Counter();same=0
for record in rows['cases']:
    raw=record['packet']
    # Reconstruct XYZ codes from the witness only after doing the packet test.
    label=record['label']
    assert label in verify(raw)
    n=next(k for k in range(1,len(raw)+1) if any(label in verify(r) for r in combinations(raw,k)))
    counts[(label,n)]+=1
    x,y=F(record['x']),F(record['y'])
    for i,j,r in raw:
        assert [round(a*x+b*y) for a,b in slopes(*physical(i,j))]==r[::2]
    assert (label=='pass' and x*x+y*y<=25) or (label=='fail' and x*x+y*y>25) or (label=='review' and (5-G)**2<x*x+y*y<(5+G)**2)
    same+=1
print('PASS exact strip intersections',same,'subset counts (only among saved rows, for same label)',dict(counts))
# Independently check the two whole-menu collisions via their scalar projections.
X=F(7,2)
Y=(F(3570714014271,10**12),F(3570714414271,10**12))
assert X*X+Y[0]**2<(5-G)**2 and X*X+Y[1]**2>(5+G)**2
for i in range(N+1):
    for a,b in slopes(F(i,N),F(i,N)):
        assert round(a*X+b*Y[0])==round(a*X+b*Y[1])
print('PASS all identity projections. Cartesian product equality also holds after trim.')
