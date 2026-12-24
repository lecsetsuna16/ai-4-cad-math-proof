"""Recheck certificates without selector. Rational chord identities, lifted trims, physical packing."""
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations,product
from functools import lru_cache
import json,math,gzip
if not __debug__:raise RuntimeError
@lru_cache(None)
def c(x):
    x=x%4
    if x>3:x-=4
    o=1
    if x>1:x-=2;o=-1
    return o*(1-x*x)/(1+x*x),o*2*x/(1+x*x)
def sq(X,Y):return sum((a-b)**2 for a,b in zip(X,Y))
def margin(x,y):
    w=F(1,128)
    assert y-w>-1 and y+w<F(3,2)
    for q in [-4,0,4]:
        assert abs(y-F(9,8))>F(19,256)+w or x+w<q-F(3,8) or x-w>q+F(7,8)
        for a,b in [(F(121,128),F(9,8)),(F(17,8),F(-5,8))]:
            assert max(0,abs(a+q-x)-w)**2+max(0,abs(b-y)-w)**2>F(1,256)
@lru_cache(None)
def upper(l,r,t,v):
    # Angular arguments are increasing in the lift. Over a half-turn,
    # each coordinate chord attains its maximum at an endpoint pair.
    assert max(abs(l-v),abs(r-t))<=2
    return max(sq(c(x),c(y))for x,y in product((l,r),(t,v)))
def radial(x,y):
    return 5 if x<=0<=y else 4+max(c(x)[0],c(y)[0])
def run():
    records=json.loads(Path('Strips41.json').read_bytes())
    for z in records:
        b=z['b'];n=2**b;r=F(z['radius']);h=F(4,n);e=F(1,256)
        assert (b,r)in [(6,F(2,5)),(7,F(7,20))]
        K=z['levels'];M=F(0);addresses=set()
        assert {i for i,*_ in z['paths']}==set(range(n))
        for i in range(n):
            x=i*h;last=0
            for a,j,u,v in z['paths']:
                if a!=i:continue
                y=j*h-1;assert 0<=j<=n;addresses.add((a,j));margin(x,y)
                assert u==last<v<=K;last=v
                left=F(5*u,2*K)-1;right=F(5*v,2*K)-1
                t=upper(left,right,y-e,y+e)
                s=upper(x-h/2,x+h/2,x-e,x+e)
                M=max(M,t+s*radial(left,right)*radial(y-e,y+e))
            assert last==K
        assert M==F(z['upper_squared']) and M<r*r and z['asks']==len(addresses)
        Y=[]
        for i,j in z['packing']:
            x=F(i,32);y=F(j,16);margin(x,y)
            m,k=c(x);l,v=c(y)
            Y.append(((4+l)*m,(4+l)*k,v))
        assert all(sq(v,u)>4*r*r for u,v in combinations(Y,2))
        h0=h*2;p=h0/2
        # Any coarser-grid address at the selected source peak may be displaced
        # by one horizontal sign. Pick the worse angular separation.
        worst=min(max(sq(c(p),c(j*h0+d))for d in [-e,e])for j in range(n//2))
        lo=min(25*worst,15*worst+4)
        assert lo>r*r
        print('chord',r,'b',b,'queries',len(Y),len(addresses),'coarse min D (nm lower)',math.isqrt(lo*10**12//1))
if __name__=='__main__':run()
