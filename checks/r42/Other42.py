"""Conditioning, different denominators, oversampling, and rank-vs-task controls."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
def legal(p):
    return min(sum((q-F(k,4))**2 for q in p)for k in (1,3))>=F(1,256)
def d(w,u,v):
    return F(31,10)+F(7,5)*2*(1+w)*u*(1-u)/(1+(w-1)*u)*4*v*(1-v)
def run():
    T=[F(0),F(1,2),F(1)]
    for p in product(T,repeat=2):assert legal(p)and d(1,*p)==d(400,*p)
    x=F(1,21);peak=d(400,x,F(1,2));assert F(11,2)<peak<=6
    # Effective dimension five in six separated cardinal functions.
    G=list(product([F(1,8),F(1,2),F(7,8)],[F(1,8),F(7,8)]))
    def b(x):
        t=abs(x)*32
        if t<=1:return 1-F(2,3)*t**2
        return F(4,3)*max(0,F(3,2)-t)**2
    assert all(legal((s+u,t+v))for s,t in G for u,v in product([F(-1,16),0,F(1,16)],repeat=2))
    assert all(max(abs(x-z),abs(y-w))>F(1,8)for (x,y),(z,w)in product(G,repeat=2)if(x,y)!=(z,w))
    for j in range(6):
        v=[F(1)if i==j else -F(1,5)for i in range(6)];assert sum(v)==0
        for i,(x,y)in enumerate(G):
            z=sum(a*b(x-h)*b(y-k)for a,(h,k)in zip(v,G))
            assert z==v[i]
            if i!=j:assert abs((F(9,2)+z)-F(22,5))<=F(1,10)
    # Full rank but an unusable layout: all u between 0 and 1/8.
    K=list(product([F(0),F(1,16),F(1,8)],T))
    assert all(legal((x,y))and F(0)<=x*x*F(11,10)/(1+x*y/4)<=F(1,5) for x,y in K)
    # Original seven-bit ring regression.
    J=[0,14,28,42,56,71,85,99,113];u=max(j-i for i,j in zip(J,J[1:]+[128]))
    v=F(128,5)*F(u,32)**2/8;assert v==F(45,64)
    assert F(27,5)-v>F(23,5) and F(47,10)-(F(27,5)-v)==F(1,320)
    obj=dict(old_ring_gap=F(u,32),old_ring_real=F(27,5)-v,new_weight_peak=peak,oversample=G,badly_spaced=K)
    print('unknown weight high',peak,'common nine data; 6 separated sites; b7 deficit',F(1,320))
    Path('Other42.json').write_text(json.dumps(obj,default=str,indent=1),encoding='utf8')
if __name__=='__main__':run()
