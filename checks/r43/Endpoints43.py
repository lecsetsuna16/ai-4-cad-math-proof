"""Half-open source cells versus their closures. No floating comparisons."""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import json
if not __debug__:raise RuntimeError
def read(k):return json.loads(Path(k+'43.json').read_bytes())
def key(a,k):return (a+2)*2**k//16
def run():
    R=read('Vector');K=read('Table')
    a=tuple(map(F,R[31]['key']));b=tuple(map(F,R[35]['key']))
    assert a==(F(31,5),F(31,5),0,0)and b==(F(31,5),F(31,5),F(22,5),F(22,5))
    for i,x in [(31,(6,6,0,0)),(35,(6,6,2,-2))]:
        depths=(1,1,3,3)if i==31 else (1,1,2,0)
        for h,j,y in zip(a if i==31 else b,depths,x):
            assert key(h,j)==key(y,j)
        assert K['hardbits']['local'][str(i)][0]==sum(depths)
        assert K['hardpoles']['local'][str(i)][0]==(4 if i==31 else 3)
    # (u,v)=(1/2,1/3): G=1/2, top pair masses 1/6 each, low pair 1/12 each.
    weights=[F(1,6),F(1,6),F(1,12),F(1,12)]
    for y in ((6,6,0,0),(6,6,2,-2)):
        assert sum(x*i for x,i in zip(y,weights))==2
    # For w=1 and the first y, G_upper = 9 u(1-u) v(1-v)^2 <= (1-X^2)/3.
    # The transverse component ratio squared equals X^2/400 and
    # (1-X^2)^2*(1+X^2/400) <= 1.
    assert F(9,4)*F(1,3)*F(2,3)**2==F(1,3)
    assert 3+2==5 and 3+F(4,1)/(1+F(63,64))>5
    # At w=1 (modified protocol) the full upper corner remains strictly bad.
    assert 3+F(1,6)*sum(a)>5
    # The two leading high bits suffice locally under the promise.
    # All lower amplitudes can be -2. v=1/4, s=1/2.
    assert 3+F(9,4)*F(1,4)*F(3,4)*(F(6)*F(3,4)-2*F(1,4))>F(9,2)
    assert K['gapbits']['local']['35'][0]==2 and K['gappoles']['local']['35'][0]==2
    out=dict(half_open='strict > 5',closed='equality attainable at w=1',
       top_hard=[3,4],top_gap=[2,2],zero_lower_pair=[4,8])
    # Scalar finite prefix impossibility at exact threshold even with w supplied.
    w=F(5,9);t=5+3*w
    assert (t-4).denominator==3 and t==F(20,3)
    for k in [1,2,8,50,200]:
        step=F(4,2**k);j=(t-4)//step;r=4+(j+1)*step
        y=(t+r)/2;assert (y-4)//step==j
        assert 4+(t-4)/(1+3*w)==5<4+(y-4)/(1+3*w)
    out['scalar_threshold']=str(t)
    Path('Endpoint43.json').write_text(json.dumps(out,indent=1),encoding='utf8')
    print('continuous hard certificates and closure witness',out)
if __name__=='__main__':run()
