"""Independent test of the consequences of excluding the circular boundary.
Uses the public five-face chart, exact physical coordinates and nearest-even readout.
The L-shaped hole starts at (1/16,1/16) and has step 1/16. See the audit note.
"""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
cfg=json.loads((Path(__file__).resolve().parent/'Visible30.json').read_text())
boxes=[list(map(F,s))for s in cfg['registered_boxes']]
p=cfg['precision'];D=2**p
def addr():
    for n,(xl,xh,yl,yh) in enumerate(boxes):
        for i,j in product(range(1,D),repeat=2):
            yield n,i,j,xl+(xh-xl)*i/D,yl+(yh-yl)*j/D
def valid(x,y,c):
    if x>F(7,4) and y>F(3,4):return False
    if F(1,16)<x<F(3,16) and F(1,16)<y<F(3,16) and (x<F(1,8) or y<F(1,8)): return False
    return (x-c)**2+(y-F(1,2))**2>=F(1,16)
def z(x,y,w):
    u=x-(x>=1)
    b=4*u*(1-u)*y*(1-y)
    return (20 if x>=1 else 24)*w*b/(1+(w-1)*b)
def peak(c,w):
    b=F(49,256)if c==F(1,2) else F(15,64)
    return max(24*w*b/(1+(w-1)*b),20*w/(3+w))

if not __debug__:
    raise RuntimeError("enable assertions")
assert p==3 and cfg['gate_K']==[24,20]
assert len(list(addr()))==245
for c,w in [(F(1,2),F(1)),(F(3,8),F(49,57))]:
    pts=[t for t in addr() if valid(t[-2],t[-1],c)]
    delta=F(1,1000)
    e1,e2=peak(c,w-delta),peak(c,w+delta)
    assert e1<5<e2 and len(pts)==214
    diff=[]
    for k,i,j,x,y in pts:
        lo,hi=round(z(x,y,w-delta)),round(z(x,y,w+delta))
        if lo!=hi:
            diff.append((k,i,j,x,y,lo,hi))
    assert len(diff)==1
    k,i,j,x,y,r1,r2=diff[0]
    boundary=(x-c)**2+(y-F(1,2))**2==F(1,16)
    assert boundary==(c==F(1,2))
    if boundary:
        assert (x,y,r1,r2)==(F(1,2),F(3,4),4,5)
    else:
        assert (x,y,r1,r2)==(F(23,88),F(57,299),2,3)
    print("center",c,"peaks",float(e1),float(e2),"sole separating address",diff[0],
          "on circular boundary",boundary)
print("PASS boundary sensitivity")
