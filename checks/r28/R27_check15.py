"""Separate exact integer check of every template address, using the rounded coefficients.
Run after R27_shear15.py. No imports from that program. Python 3.11+.
"""
import json
from fractions import Fraction as F
from pathlib import Path
if not __debug__:raise RuntimeError("enable assertions")
Q=2**34
N=2**15
guard=F(json.loads(Path(__file__).with_name("R27_shear15.json").read_text(encoding='utf8'))["guard"])
def nearest(a,b):
    q,r=divmod(Q*a,b)
    return q+int(2*r>b or (2*r==b and q%2))
phase={(6*r)%13:r for r in range(-6,7)}
assert len(phase)==13
total=0
for T,start,C,gap,eps in [(1,1024,5041,31050,1476),(9,7089,24655,6349,1578)]:
    L=13*C
    sd=2500000*L
    center=250000*T
    dd=5*8000*N
    for k in range(L+1):
        r=phase[k%13]
        i=start+(k-6*r)//13
        j=i+r
        assert 0<i<N and 0<j<N and 7*i+6*j==13*start+k
        assert 13*abs(r)<=min(7*i+6*j,13*N-7*i-6*j,78)
        sn=(center-909)*L+1818*k
        u=nearest(sn*dd-2*r*sd,sd*dd)
        v=nearest(sn*dd+3*r*sd,sd*dd)
        assert 0<u<Q and 0<v<Q and 4*v>=u
        mn=5*(sn-center*L)*sd
        md=2*sn*(sd-sn)
        assert md>0
        if k:
            assert 3*u+2*v>prev
            assert 0<(mn*pd-pn*md)*10**11<=gap*md*pd
        else:assert 10**6*mn < -10001*md
        prev=3*u+2*v
        pn,pd=mn,md
        # For all (x,y,z) in the box, e=x+2y+z-5:
        # (f-t)/(u*(2-u-v)) = m - y + gain*e + perturbation, after rescaling.
        A=u*(2*Q-u-v)
        P=(prev-T*(Q//2))*Q
        assert A>0
        assert (10*abs(P*md-mn*A)+abs(v-u)*Q*md)*10**11 <= 10*A*md*eps
        if T==1:assert 0<u*Q*1000<=556*A
        else:assert u*Q*1000>=4981*A
    assert 10**6*mn>10001*md
    if T==1:assert L<=2**16
    print('Band',T,'/2 checked',L+1,'grid positions')
    total+=L+1
errsum=F(1476+1578,10**11)
assert errsum<guard<F(1,10**6)
radius=(F(31050+6349,10**11)+guard+errsum)/F(4425,1000)
assert radius<F(1,10**7)
print('OK total',total,'guard',float(guard),'radius bound',float(radius),'exact:',radius)
