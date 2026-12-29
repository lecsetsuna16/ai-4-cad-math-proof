from fractions import Fraction as Q
from math import comb
import json
from pathlib import Path
assert __debug__
def B(t):return [comb(3,i)*t**i*(1-t)**(3-i) for i in range(4)]
def net(H,h,s):
    assert len(H)==4 and all(len(r)==4 and all(len(x)==4 and Q(x[-1])>0 for x in r) for r in H)
    # Homogeneous components degree 3; 4-by-4 identity test, no division.
    for i in range(4):
        for j in range(4):
            t,v=Q(i,3),Q(j,3);D=1+t*(1-t)
            X=[sum(a*b*Q(y[k]) for a,r in zip(B(t),H) for b,y in zip(B(v),r)) for k in range(4)]
            assert X==[10*t*D,2*s*v*D,5*h*t*(1-t)*(1-v)**3/1000,D]
D=json.loads(Path(__file__).with_name('strip.json').read_bytes())
A=D['a'];fees=D['fees']
assert A==[0,12,4] and fees==[2,1,2] and len(D['tests'])==14
for H,h,s in zip(D['original'],A,[0,1,-1]):net(H,h,s)
for row in D['tests']:
    r=row['caps'];e=row['slack'];p=row['answer']
    if 'conflict' in p:
        i,j=p['conflict']
        assert A[i]-A[j]-r[i]-r[j]-e*((i>0)+(j>0))==Q(p['gap'])>0
        continue
    Z=list(map(Q,p['z']));assert len(Z)==len(p['nets'])==3
    assert max(abs(x-Z[0]) for x in Z)<=e
    for H,h,s in zip(p['nets'],Z,[0,1,-1]):net(H,h,s)
    a=[abs(x-y) for x,y in zip(A,Z)]
    assert all(x<=y for x,y in zip(a,r))
    # Independent integer enumeration. Integral interval ends and slopes give integer minimizers.
    lo=min(sum(abs(x-y)*c for x,y,c in zip(A,(z,h,k),fees))
           for z in range(-r[0],r[0]+1) for h in range(z-e,z+e+1) for k in range(z-e,z+e+1)
           if abs(h-12)<=r[1] and abs(k-4)<=r[2])
    assert Q(p['cost'])==lo==sum(x*y for x,y in zip(a,fees))
    print(r,e,Z,lo)
# Three equal planar disks. All pairs touch/overlap, but common feasibility fails.
assert 6**2+10**2<12**2 and 10>6
print('PASS 55: 14 prices and feasibility decisions, positive rational wall identities')
