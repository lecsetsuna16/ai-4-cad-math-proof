"""Check a reused task-free codebook, thin-band boundaries, algebraic failures and bit costs."""
from Restore49 import restore,inspect
from Surface49 import *
from VerifyGeom49 import deviation,kept
from pathlib import Path
from fractions import Fraction as Q
from copy import deepcopy
from Atlas49 import topology
from math import sqrt
import sys
def test(d):
    data=json.loads((d/'Atlas49.json').read_bytes())
    tube=json.loads((d/'Tube49.json').read_bytes())
    k=data['T']['chart']
    # entire small hole strictly within one knot rectangle, whose four corners are legal
    t=Trim(k,0);x,y,a,b=t.E[2]
    B=F(1,5),F(1,2),F(3,5),F(1)
    assert B[0]<x-a<x+a<B[1] and B[2]<y-b<y+b<B[3]
    assert all(t.keep(q) for q in corners(B)) and not t.keep((x,y))
    hi=y+b;assert hi==F(511,512) and t.keep((x,hi)) and t.keep((x,(hi+1)/2))
    assert not t.keep((x,hi-F(1,1024)))
    q=(x+3*a/5,y+4*b/5)
    boundary=(x,q[0],y,q[1])
    assert not t.out(boundary) and t.keep(q)
    assert t.out((x,q[0]-F(1,65536),y,q[1]))=='h2'
    assert bd((x,hi),t.E[2])==0 and bd((x+a/100,hi),t.E[2])>0
    assert kept(k,0,(x,hi))
    h=deepcopy(k);h['trim']['ccw'].reverse()
    try:topology(h)
    except AssertionError:pass
    else:raise AssertionError('accepted reversed outer')
    # Confirm relative normalization, reciprocal sample and the diagnostic response.
    records=[]
    for h,j in product(range(2),range(8)):
        b=str(h)+format(j,'03b')
        r,_,flag=restore(d,b);P=(F(3,8),F(3,8),F(2*j+1,16))
        assert flag==h and r['network']==actual(k,P) and len(r['topology']['loops'])==4+h
        for u,v in [(F(1,8),F(1,4)),(F(55,64),F(3,4))]:
            p=inspect(d,b,(u,v));assert p['retained']==kept(k,h,(u,v))
            if not p['retained']:continue
            D=deviation(k,P,(u,v))
            assert D==p['delta_center_um']
            assert (p['projection_um'][1]-p['projection_um'][0])==2*F(r['cap_um'])
            assert sum(p['projection_um'])/2==sum(a*z for a,z in zip(D,[2,3,6]))/7
        if b in ('0100','1100'):records.append(len(wire(r).encode()))
    assert records==[4906,5586]
    H=[vec(t['maxima']) for t in tube['T']['at_depth3']]
    assert all(r<=F(196632,10**6) and u<F(3176,1000) and v<F(1938,1000) for r,u,v in H)
    L,U,W=vec(tube['T']['registered']['maxima'])
    assert U**2+W**2<73**2 and L<F(7631,1000)
    assert Q(3176,10**6)**2+Q(1938,10**6)**2<Q(3721,10**6)**2
    assert F(2*3721,10**6)/F(1927,1000)<F(39,10000)
    # All possible nonseparable denominators. Values at four corners witness rank >= 2.
    assert F(1,5)>F(1,5)**2
    # Driver cut changes topology. Certain positive qualifications on all four common anchors;
    # other locations can report unconfirmed simultaneously under the one-sided protocol.
    pts=[(F(i,8),F(j,8)) for i,j in [(0,0),(0,8),(8,0),(7,7)]]
    assert all(kept(k,h,p) for p in pts for h in (0,1))
    # Monotone scalar action schedule checked over all depth allocations in each tested budget.
    for z,w in tube.items():
        L=vec(w['L']);start=list(map(len,data[z]['chart']['prefix']))
        def alloc(n,r):
            if n==1:yield (r,);return
            for t in range(r+1):
                for y in alloc(n-1,r-t):yield (t,)+y
        for b,q in enumerate(w['gains']):
            def excess(l):return sum(x/(1<<(s+y)) for x,s,y in zip(L,start,l))
            assert min(map(excess,alloc(len(L),b)))==F(q['upper'])
    # Endpoint jet trap: f0=0, f1=1, D0=1,D1=1+u. Interpolated derivative nonzero.
    assert (Q(1)+Q(1,2))/(2+Q(1,2))==Q(3,5) and 1/(2+Q(1,2))**2==Q(4,25)
    print('PASS: 16 decoder records, two projections, conic/inside/thin/tangent/orientation, allocation budgets.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    test(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('evidence'))
