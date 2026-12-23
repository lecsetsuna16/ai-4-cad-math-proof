"""Audit R34 at D,F directly from its public sheet. Rational interval root witnesses."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
import json
if not __debug__:raise RuntimeError("assertions required")
def run():
    d=json.loads(Path('R34sheet.json').read_text())
    p={Q(x):list(map(Q,c)) for x,c in d['rows']}
    h=Q(1,2);g=Q(d['gamma']);a=h-g;b=h+g
    e=Q(d['noise_um'])/Q(d['step_um'])
    rho=Q(d['position_um'],d['size_um'])
    assert Q(d['step_um'])==Q(d['scale'])==Q(1,8) and e==Q(3,20)
    assert rho<Q(d['flat']) and d['depth']==4
    for x in (Q(9,16),Q(13,16)):
        w=rho+Q(d['clearance_um'],d['size_um'])
        X,Y,r=map(Q,d['circle'])
        assert min(x,1-x,h)>w and max(0,abs(h-Y)-w)**2+max(0,abs(x-X)-w)**2>r*r
        assert h+w<Q(d['corner'][1]) and x-rho>Q(d['cap'])
        assert all(abs(t-x)>rho+Q(d['width']) for t in p if t!=x)
    cols=list(zip(p[Q(9,16)],p[Q(13,16)]))
    assert list(map(sum,cols))==[0,16,0,6,-6,0]
    m=1-rho**2/(1+h-rho)
    def values(s,u,v):
        return tuple(sum(x*y for x,y in zip(t,(1,s,s*s,u,v,u*v))) for t in zip(*cols))
    assert cols[2]==(0,0)
    # Multiaffine ranges at the two classes, relaxing the width.
    def box(I):
        out=list(zip(*(values(*x) for x in product(I,(-1,1),(-1,1)))))
        return [[min(v),max(v)] for v in out]
    A=box((0,a));B=box((b,1))
    assert max(round(r+e) for l,r in A)==14 and min(round(l-e) for l,r in B)==-6
    R=max(abs(x) for I in A+B for x in I)
    def N(k):return min(k-e-h,(k-e-h)/m)
    def U(k):return -N(-k)
    # Any feasible sum 8 would need both codes in this range, even on one side.
    L,k=min((N(i)+N(8-i),i) for i in range(-6,15))
    H,j=max((U(i)+U(8-i),i) for i in range(-6,15))
    W=(L-16*a)/6; V=(16*b-H)/6
    assert 0<V<W==Q(8993861,179879880)<Q(1,20)
    assert V==(Q(3,10)-Q(293,20)*(1/m-1))/6
    assert 16*a+6*W+2*(h+e+R*(1-m))<9 and 16*b-6*W-2*(h+e+R*(1-m))>7
    def witness(width,low):
        s=a if low else b
        def xy(t):return (t+width,t) if low else (t,t+width)
        def residual(t):
            D,F=values(s,*xy(t))
            return D-N(14) if low else U(-6)-F
        left,right=Q(0),1-width
        assert residual(left)<0<residual(right)
        for _ in range(56):
            q=(left+right)/2
            if residual(q)<0:left=q
            else:right=q
        assert residual(left)<=0<=residual(right)
        J=16*s+(6*width if low else -6*width)
        D,F=(N(14),J-N(14)) if low else (J-U(-6),U(-6))
        raw=(D+e,m*F+e) if low else (m*D-e,F-e)
        assert tuple(map(round,raw))==(14,-6)
        return dict(width=width,low=low,root=[left,right],ideal=[D,F],before_round=raw)
    z=dict(gain=m,pass_box=A,reject_box=B,first_sum8=V,first_conflict=W,
           equality=[witness(W,True),witness(W,False),witness(V,False)])
    Path('Width35.json').write_text(json.dumps(z,indent=1,default=str))
    print('sum=8 begins',V,float(V),'conflict',W,float(W))
    print([list(map(str,t['before_round'])) for t in z['equality']])
if __name__=='__main__':run()
