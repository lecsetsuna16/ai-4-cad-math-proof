"""Polynomial proof for five-neighbour decoding. Integer arithmetic."""
import json
from pathlib import Path
from fractions import Fraction as Q
from math import comb
from itertools import product
def coefs(i,L,xi,k):
    Z=[(j,-j*d) for j,d in zip(range(-2,3),L)]
    p={(0,0):(-1)**abs(i)}
    # poly in t,w 
    for j,(a,b) in zip(range(-2,3),Z):
        if i==j:continue
        G={}
        for (t,w),v in p.items():
            for l,u,val in [(t+1,w,v),(t,w,-a*v),(t,w+1,-b*v)]:G[l,u]=G.get((l,u),0)+val
        p=G
    D={}
    for (t,w),v in p.items():
        for l,b,a in [(0,0,6),(2,0,2),(3,1,2*xi),(4,2,k),(4,0,2)]:
            if t>=l:D[t-l,w+b]=D.get((t-l,w+b),0)+a*comb(t,l)*v
    return D
def test(c=16,H=256,N=4):
    stats=[]
    for i in range(-2,3):
        low=10**60;zeros=0;ct=0
        for L in product(*[([c-4,c+5] if j and i!=j else [0]) for j in range(-2,3)]):
            for xi,k in product([-1,1],[-1,2]):
                D=coefs(i,L,xi,k)
                for a in range(-N//2,N//2):
                    for u in range(5):
                        for v in range(5):
                            h=sum(y*H**(4-b)*comb(v,b)*(12//comb(4,b))*N**(4-r)*sum(comb(r,l)*a**(r-l)*comb(u,l)*(12//comb(4,l)) for l in range(r+1)) for (r,b),y in D.items())
                            ct+=1
                            assert type(h) is int and h>=0,(i,L,xi,k,a,u,v,h)
                            if h==0:zeros+=1
                            else:low=min(low,h)
        stats.append([i,ct,zeros,low])
    return dict(H=H,c=c,N=N,scale=144*H**4*N**4,checks=stats)

if __name__=='__main__':
    cert=test()
    print(cert)
    Path(__file__).with_name('cell.json').write_text(json.dumps(cert,indent=1),encoding='ascii')
