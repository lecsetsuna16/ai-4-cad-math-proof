"""Additional adversaries for exact weight-image reuse. The universal statements use the paper."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
if not __debug__:raise RuntimeError
def r(z,u):
    w,y=z;return w-F(5,8)+2*u*y-u*u
def run():
    out=[]
    for k in [2,4,8,16,32,64]:
        y=F(1,2**(k+2));w=F(5,8);v=1-y
        # For every positive grid index, u>=4y. For u=0, equality.
        assert F(7,8)<=v<1 and r((w,y),0)==0 and r((w,y),4*y)<0
        assert r((w,y),y)==y**2>0
        if k<=8:assert all(r((w,y),F(j,2**k))<=0 for j in range(2**k+1))
        out.append([k,w,v,y,y*y])
    assert max(r((F(9,16),F(1,16)),u)for u in [0,F(1,16),1])<0
    # Two chains with strict room. Drop a different link each time.
    cuts=[]
    for d in range(2,13):
        l=F(9,16);h=F(11,16);e=F(1,2**10)
        def links(z):
            return [y-x-e for x,y in zip(z,z[1:]+[l])]+[x-y-e for x,y in zip(z,z[1:]+[h])]
        assert max(links([F(5,8)]*d))<0
        for side in [-1,1]:
            a=l if side<0 else h
            z=[a+side*e*(d-j) for j in range(d)]
            assert max(links(z))<=0
            for k in range(d):
                u=[x+(side*e if j<=k else 0)for j,x in enumerate(z)]
                errors=[i for i,t in enumerate(links(u))if t>0]
                assert errors==[k+(d if side>0 else 0)]
                assert all(F(1,2)<s<F(3,4)for s in u)
        cuts.append([d,l-d*e,h+d*e,2*d])
    Path('Limits43.json').write_text(json.dumps(dict(open=out,chain=cuts),default=str,indent=1),encoding='utf8')
    print('strict endpoints',len(out),'sharp chains',len(cuts))
if __name__=='__main__':run()
