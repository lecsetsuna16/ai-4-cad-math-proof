"""A two-dimensional field with completely unannounced peak, no shrinkable signal bands."""
from itertools import product
from fractions import Fraction as F
from pathlib import Path
import json
if not __debug__:raise RuntimeError
# use 32 units per UV. Legal nominal probes must have a closed error square in the trim.
def safe(p):
    return all(1<=x<=31 for x in p) and all(
        sum(max(0,abs(x-t)-1)**2 for x in p)>=4 for t in (8,24))
def bump(x):
    x=abs(x)
    if x>=1:return F(0)
    t=max(0,8*x-7)
    return (1-t*t*(3-2*t))*(1-x*x/16)
def run():
    out=[]
    for b in (5,6,7,8):
        h=F(32,2**b);g=[i*h for i in range(2**b+1)if 11<=i*h<=21]
        # farthest admissible center covering the first yet uncovered point
        right=F(11);sel=[]
        while right<21:
            x=max(v for v in g if v<=right+F(7,8))
            sel.append(x);assert right<x+F(7,8);right=x+F(7,8)
        # Greedy packing of possible apparent peak centers with disjoint open sensor neighborhoods.
        pack=[];last=set()
        for x in g:
            ids={i for i in range(2**b+1)if abs(i*h-x)<1}
            if ids.isdisjoint(last):
                pack.append(x);last.update(ids)
        assert len(sel)==len(pack)
        W=[]
        for x in pack:
            c=max(12,min(20,round(x)))
            assert abs(c-x)<=1
            W.append([x,c,c-x])
        assert all(safe(t)for t in product(sel,repeat=2))
        gap=max(sel[0]-11,21-sel[-1],max(y-x for x,y in zip(sel,sel[1:]))/2)
        assert gap<=F(7,8)
        low=F(9,2)+bump(gap)**2-F(1,10)
        places=[[int(x/h),int(y/h)] for x,y in product(sel,repeat=2)]
        ans=round(5*low);assert ans>23
        out.append(dict(b=b,chosen=places,forced=W,worst_gap=gap,bad_code_at_least=ans))
        print('common translation',b,len(places),'forced',len(W)**2,'gap',gap,'high code',ans)
    Path('Move42.json').write_text(json.dumps(out,default=str,indent=1),encoding='utf8')
if __name__=='__main__':run()
