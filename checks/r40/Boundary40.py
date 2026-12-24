"""Exact rational witnesses for the universal-grid boundary. Units mm and micrometres.
The new meter gives either unconfirmed or the scalar observation. This is not a CAD service."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from math import floor
import json,csv
if not __debug__:raise RuntimeError
D=F(4);tau=F(5);L=F(2)
drift=F(1,20);local=F(1,20);eta=guard=F(1,32)
# The good and bad sources choose opposite common drifts, then bounded local errors.
def experiment(b,r,g):
    n=2**b;h=D/n;s=eta+guard
    wide=2*r>h+2*s
    tall=L*(h+s+eta)<2*(g-drift-local)
    base=tau-g;high=tau+g
    assert g>drift and 0<r<=D/4
    if wide and tall:
        return dict(b=b,r=str(r),gamma=str(g),case='certified',h=str(h),calls=(n+1)**2,
                    slack_um=str(2*(g-drift-local)-L*(h+s+eta)))
    if not wide:
        center=F(h,2)
        # A gap-centered square fully inside the physical panel
        while center<r:center+=h
        assert center+r<=D
        B=(center-r,center+r)*2
        mode='thickness'
    else:
        x0=(-s)%h;B=(x0,D,F(0),D)
        mode='slope'
    assert all(0<=a<a+2*r<=c<=D for a,c in zip(B[::2],B[1::2]))
    def clear(x,y):return min(x-B[0],B[1]-x,y-B[2],B[3]-y)
    def d(x):return high if not wide else max(base+2*drift,high-L*max(F(0),x-B[0]))
    assert d(B[0])==high
    count=obs=0;z=base+drift+local
    for i,j in product(range(n+1),repeat=2):
        x=i*h;y=j*h;count+=1
        if clear(x,y)<=s:
            assert min(clear(x+u*eta,y+v*eta)for u,v in product((-1,1),repeat=2))<=guard
            continue
        obs+=1
        assert wide and clear(x+eta,y)>guard
        err=z-d(x+eta)+drift
        assert -local<=err<=local and d(x+eta)-drift+err==z
    return dict(b=b,r=str(r),gamma=str(g),case=mode,h=str(h),calls=count,values=obs,common=str(z),box=list(map(str,B)))
def run():
    R=[]
    for b in range(1,7):R.append(experiment(b,F(1,4),F(1,2)))
    for k in [-1,0,1]:
        R.append(experiment(4,F(3,16)+F(k,1024),F(1,2)))
        R.append(experiment(4,F(1,4),F(71,160)+F(k,1000)))
    assert [v['case']for v in R]==['thickness']*3+['certified']*3+['thickness','slope']*2+['certified']*2
    Path('Boundary40.json').write_text(json.dumps(R,indent=1),encoding='utf8')
    for x in R:print(x)
if __name__=='__main__':run()
