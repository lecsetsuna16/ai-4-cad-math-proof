"""Exact editing of a shared edge and two clamped wall strips."""
from fractions import Fraction as Q
from itertools import combinations
import json
from pathlib import Path
def evaluate(a,caps,fees,slack=0):
    # The first coordinate is the space edge. Only the two traces get distance slack.
    b=[Q(u)+(slack if i else 0) for i,u in enumerate(caps)]
    lower,k=max((u-v,i) for i,(u,v) in enumerate(zip(a,b)))
    upper,j=min((u+v,i) for i,(u,v) in enumerate(zip(a,b)))
    if lower>upper:return dict(conflict=[k,j],gap=lower-upper)
    clip=lambda x,l,r:max(l,min(r,x))
    def price(z):
        h=[z]+[clip(x,z-slack,z+slack) for x in a[1:]]
        v=[abs(x-y) for x,y in zip(h,a)]
        assert all(x<=y for x,y in zip(v,caps))
        return sum(x*y for x,y in zip(v,fees)),v,h
    cost,moves,levels=min(price(z) for z in {lower,upper}|{clip(u+v,lower,upper) for u in a for v in [-slack,0,slack]})
    return dict(z=levels,paid=moves,cost=cost)
def strip(a,s):
    # W=1+t(1-t); degree elevated to 3. Cartesian lengths in mm.
    def elev(x):return [x[0],(x[0]+2*x[1])/3,(2*x[1]+x[2])/3,x[2]]
    w=[Q(1),Q(3,2),Q(1)]
    X=[Q(0),w[0]*10/3,w[1]*20/3,w[2]*10]
    return [[[x,2*s*y*j/3,z/1000 if j==0 else Q(0),y] for j in range(4)]
          for x,y,z in zip(X,elev(w),elev([Q(0),Q(5*a,2),Q(0)]))]
def build():
    A=[0,12,4];fees=[2,1,2]
    cases=[]
    for caps in [[0,11,4],[0,12,4],[4,7,7],[6,6,6],[12,12,12],[12,0,0],[5,7,7]]:
        for slack in (0,1):
            row=evaluate(A,caps,fees,slack)
            if 'z' in row:row['nets']=[strip(h,s) for h,s in zip(row['z'],[0,1,-1])]
            cases.append(dict(caps=caps,slack=slack,answer=row))
    return dict(a=A,fees=fees,original=[strip(h,s) for h,s in zip(A,[0,1,-1])],tests=cases)
if __name__=='__main__':
    Path(__file__).with_name('strip.json').write_text(json.dumps(build(),default=str,separators=(',',':')),encoding='ascii')
