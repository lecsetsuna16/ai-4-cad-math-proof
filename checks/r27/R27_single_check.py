"""Independent 3D polytope readout of saved packets, with integer vertices.
Only the active strip addresses used by the generator are part of this format.
No interpolation estimates or imports from the generator."""
from fractions import Fraction as F
from math import lcm
from itertools import combinations
from collections import Counter
from pathlib import Path
import json
if not __debug__:raise RuntimeError('enable assertions')
P=json.loads(Path(__file__).with_name('R27_single.json').read_text(encoding='utf8'))
assert [P['p'],P['b'],P['r']]==[15,34,31]
G=F(1,10**7)
def loc(x):return F(round(x*2**34),2**34)
def form(i,j):
    assert 2048<=i<=30720
    if 2048<=j<=14336:
        r=j-2048
        v=F(1,4)+(F(r,12288)-F(1,2))/2**31
    else:
        assert 18432<=j<=30720
        r=30720-j
        v=F(3,4)+(F(1,2)-F(r,12288))/2**31
    u=loc(F(29,100)+F(42*((i-2048)*12288+r),100*28672*12288))
    v=loc(v)
    assert 0<u<1 and 0<v<1 and v>=u/4
    return (u,u*u+u*v,v)
def dot(a,b):return sum(i*j for i,j in zip(a,b))
def cross(a,b):
    x,y,z=a;h,k,w=b
    return (y*w-z*k,z*h-x*w,x*k-y*h)
def outer(rows):
    cuts=[((10,0,0),31),((-10,0,0),-29),((0,100,0),1),((0,-100,0),1),((0,0,10),21),((0,0,-10),-19)]
    for i,j,n in rows:
        a=form(i,j)
        d=lcm(2,*(e.denominator for e in a))
        for s in (-1,1):
            cuts.append((tuple(int(d*t)*s for t in a),s*d*n+d//2))
    vals=[]
    for (a,A),(b,B),(c,C) in combinations(cuts,3):
        x=cross(b,c);d=dot(a,x)
        if not d:continue
        v=[A*i+B*j+C*k for i,j,k in zip(x,cross(c,a),cross(a,b))]
        if d<0:d=-d;v=[-e for e in v]
        if all(dot(h,v)<=k*d for h,k in cuts):
            vals.append(F(v[0]+2*v[1]+v[2],d))
    assert vals
    return min(vals),max(vals)
summary=Counter()
for case in P['cases']:
    lo,hi=outer(case['packet'])
    label=case['label']
    assert (label=='pass' and hi<=5)or(label=='fail' and lo>5)or(label=='review'and lo>5-G and hi<5+G)
    x=list(map(F,case['source']))
    assert all(round(dot(form(i,j),x))==a for i,j,a in case['packet'])
    summary[label]+=1
print('PASS independent joint 3D interval check',dict(summary))
