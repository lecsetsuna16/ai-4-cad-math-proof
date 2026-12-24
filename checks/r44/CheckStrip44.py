"""Verify physical loss brackets using endpoints and stationary values, without importing the optimizer."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from functools import cache
import json
D=2**40
def below(x,y,t):
    # At the crossing of two retained tangent lines. At the right end y=2-x.
    a=(x+y)/2;b=x*y
    def val(u):return (2*a*u-u*u-b)-t*(1+2*a*u*(1-u)+b*u*u)
    v0,v1=val(F(0)),val(F(1));A=2*(v0+v1-2*val(F(1,2)));B=v1-v0-A
    return v0<=0 and v1<=0 and (A>=0 or not 0< -B/(2*A) <1 or val(-B/(2*A))<=0)
@cache
def ceil(x,y):
    a=-1;b=D
    while b-a>1:
        c=(a+b)//2
        if below(x,y,F(c,D)):b=c
        else:a=c
    return b
def verify():
    data=json.loads(Path('Strip44.json').read_bytes());assert D==data['unit']
    assert len(data['grid'])==36
    for r in data['grid']:
        n,m=r['n'],r['m']
        tab=[]
        for idx in combinations(range(1,n+1),m):
            seq=(0,)+idx+(2*n-(idx or [0])[-1],)
            e=list(zip(seq,seq[1:]))
            tab.append((max(ceil(F(i,n),F(j,n))for i,j in e),max(j-i for i,j in e),list(idx)))
        assert list(min(tab))==r['physical']
        assert list(min(tab,key=lambda t:(t[1],t[0],t[2])))==r['vertical']
        assert min(v[1]for v in tab)==(2*n+2*m)//(2*m+1)
    for k,r in enumerate(data['continuous'],1):
        assert r['m']==k and r['lo']+1==r['hi']
        for yes,key in [(True,'highCurve'),(False,'lowCurve')]:
            T=F(r['hi'] if yes else r['lo'],D);x=F(0)
            for v in r[key]:
                y=F(v);assert x<=y<=1
                if yes:assert below(x,y,T)
                else:assert y==1 or not below(x,y,T)
                x=y
            assert below(x,2-x,T)==yes
    print('verified 36 complete grid searches and',k,'continuous physical brackets, changes',sum(r['changed']for r in data['grid']))
def margin():
    # Lower histories use the same w=1/2 even if both questions concern c.
    def p(c,w):return 4+(c-4)/(1+3*w)
    w=F(1,2)
    assert 5-p(6,F(3,4))==F(5,13)
    assert p(7,w)-5==F(1,5) and p(6,w)==5-F(1,5)
    assert p(7,F(3,4))>5-F(1,5)
    for g in (F(5,13),F(1,5),F(1,10**7),F(5,13)-F(1,10**10),F(1,5)-F(1,10**7)):
        c=4+F(5,2)*(1+g);assert 6<=c<8 and p(c,w)==5+g
        if g<F(1,5):assert c<7 and p(6,w)<5-g
        if g<F(5,13):
            r=(F(3,4)+(F(2)/(1-g)-1)/3)/2
            assert w<r<F(3,4) and p(6,r)<5-g
    print('half-open tests and common-weight three-bit obstructions passed')
if __name__=='__main__':verify();margin()
