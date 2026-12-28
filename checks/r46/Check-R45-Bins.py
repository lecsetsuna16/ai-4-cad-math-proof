"""Exact check of one surface feature used for quantized grouping.
This is the stated scalar rule and a stand-alone reconstruction of its
float32 tensor inputs. It does not load the third-party model or any STEP.
"""
from fractions import Fraction as F
from itertools import product
from struct import pack,unpack
def f32(x):return unpack('<f',pack('<f',float(x)))[0]
def code(x,bits):
    return int(f32(f32(1+f32(x))*((1<<bits)-1))/2)
def tensors(h):
    a=[F(-1)]*400
    for i,j in product(range(4),repeat=2):
        z=8 if (i,j)==(1,1) else (h if (i,j)==(1,2) else 0)
        k=4*(10*i+j)
        a[k:k+4]=[F(2*i-3,3),F(2*j-3,3),(F(z)-4)/1500,F(1,2)if i==1 else F(1)]
    return list(map(f32,a))
def peak(h):return F(96)/(24-h)
def exact(h,b):
    x=(F(h)-4)/1500
    return ((1<<b)-1)*(1+x)//2

if __name__=="__main__":
    if not __debug__:raise RuntimeError("assertions required")
    assert 24-F(96,5)==F(24,5)
    for h1,h2 in [(0,8),(F(9,2),5)]:
        t1,t2=tensors(h1),tensors(h2)
        changed=[i for i,(p,q) in enumerate(zip(t1,t2)) if p!=q]
        assert changed==[50] and peak(h1)<5<peak(h2)
        print("heights",h1,h2,"peaks",peak(h1),peak(h2))
        print("mse",sum((p-q)**2 for p,q in zip(t1,t2))/400)
        for b in range(1,14):
            a,bad=exact(h1,b),exact(h2,b)
            assert (a,bad)==(code(t1[50],b),code(t2[50],b))
            same=all(code(x,b)==code(y,b) for x,y in zip(t1,t2))
            assert same==(a==bad)
            if b in (6,9,10,11,12,13):print("bits",b,"codes",a,bad,"same",same)
    assert exact(F(9,2),11)==1023 and exact(5,11)==1024
    assert exact(F(9,2),12)==exact(5,12)==2048
    print("PASS")
