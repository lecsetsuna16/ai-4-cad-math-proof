"""Physical X,Y in mm. Polynomial radial cap at ANY center, in squared radius q.
An explicit Bernstein polynomial certificate for the grid necessity, no quadratures."""
from fractions import Fraction as F
from math import isqrt,comb,lcm
from pathlib import Path
import json
if not __debug__:raise RuntimeError
L=10**12
def coeff(q):
    t=F(21,80);H=F(159,10);B=F(11,2);low=B-H*t*t
    if q<=t*t:return (L*(B-H*q/2))//1
    if q>=4*t*t:return (L*low)//1
    a=(low+H*(4*t*t+q)/2)*L;b=4*H*H*t*t*L*L*q
    j=a//1-isqrt(b//1)
    if (a-j)**2<b:j-=1
    assert 0<=a-j and b<=(a-j)**2 and (a-j-1<0 or (a-j-1)**2<b)
    return j
def hard(n,j):
    z=[F(11,2)];a=F(-8);i=0
    while i<n and a:
        if i>=j:a=min(F(0),(16+4*i*a)/(2+4*i))
        z.append(z[-1]+20*a/n);i+=1
    return z
def calc(n,fast=False):
    if fast:
        j=1;goal=F(4401,1000)
        while hard(n,j)[-1]>goal:j+=1
        u,v=hard(n,j-1),hard(n,j)
        w=(goal-v[-1])/(u[-1]-v[-1]);assert 0<=w<=1
        y=[a*w+b*(1-w)for a,b in zip(u+[u[-1]]*len(v),v)]
        base=lcm(*(q.denominator for q in y))
        z=[int(x*base)for x in y]+[int(y[-1]*base)]*(n+1-len(y))
    else:
        base=L;z=[coeff(F(20*i,n))for i in range(n+1)]
    a=[n*(y-x)for x,y in zip(z,z[1:])]
    chord=max(abs(2*x)for x in a)
    radial=max(abs(2*x+(4*i*(x-a[i-1]) if i else 0)) for i,x in enumerate(a))
    assert max(a)<=0
    # Upper certificate at rho = 0.31 mm by the binomial theorem
    p=961;d=200000
    c=z[-1]
    A=sum((v-c)*comb(n,i)*p**i*(d-p)**(n-i) for i,v in enumerate(z)if v!=c)
    M=F(A,base*d**n)+F(c,base)
    ok=max(chord,radial)<=16*20*base and F(22,5)<F(c,base)<=M<F(24,5)
    assert z[0]*2==11*base
    return dict(n=n,scale=base,design=int(fast),coef=z,Ht=F(chord,20*base),Hr=F(radial,20*base),accepted=ok,cap_upper_pico_um=-((-M*L)//1))
def run():
    trace=[]
    for j,mode in [(a,False)for a in range(8,13)]+[(a,True)for a in range(9,13)]:
        t=calc(2**j,mode);print(t['n'],float(t['Hr']),float(t['cap_upper_pico_um']/L),t['accepted'])
        trace.append({k:v for k,v in t.items()if k!='coef'})
        if t['accepted']:break
    assert t['accepted']
    Path('Peak42.json').write_text(json.dumps(dict(trace=trace,coef=t['coef'],scale=t['scale']),default=str,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
