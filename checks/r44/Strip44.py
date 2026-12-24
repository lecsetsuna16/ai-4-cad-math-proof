"""Parameter gap and physical excess use different objectives. Exact threshold decisions."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
from functools import lru_cache
D=2**40
def safe(x,y,t):
    # Consecutive pair or final cell. y=2-x encodes a=1,b=2x-x^2.
    # For all u, (u-x)(y-u) - t*(1+(x+y)u(1-u)+xy*u^2)<=0.
    a=1+t*(x*y-x-y);b=(x+y)*(1-t);c=x*y+t
    assert b>=0 and c>=0  # even convex quadratics when probing large loss
    return b<=a+c and ((b>=2*a)or b*b<=4*a*c)
@lru_cache(None)
def level(x,y):
    l=-1;r=D
    while r-l>1:
        m=(l+r)//2
        if safe(x,y,F(m,D)):r=m
        else:l=m
    return r
def grid(n,m):
    best=old=None;family=[]
    for S in combinations(range(1,n+1),m):
        P=(0,)+S
        k=max([2*(n-P[-1])]+[b-a for a,b in zip(P,P[1:])])
        z=max(level(F(a,n),F(b,n))for a,b in zip(P,P[1:]+(2*n-P[-1],)))
        family.append((z,k,S))
    new=min(family);k= min(x[1]for x in family);base=min(x for x in family if x[1]==k)
    assert k==(2*n+2*m)//(2*m+1)
    return dict(n=n,m=m,physical=new,vertical=base,all=len(family),changed=base[0]>new[0])
def reach(m,t,upper):
    v=F(0);r=[]
    for _ in range(m):
        a=v;N=2**56;i=int(a*N);j=N
        if safe(a,1,t):i=N
        while j-i>1:
            k=(i+j)//2
            if safe(a,F(k,N),t):i=k
            else:j=k
        v=F(j if upper else i,N)
        r.append(v)
    return safe(v,2-v,t),r
def cont(m):
    lo=0;hi=D//2
    while hi-lo>1:
        t=(lo+hi)//2
        ok,_=reach(m,F(t,D),False)
        if ok:hi=t
        else:lo=t
    while reach(m,F(lo,D),True)[0]:lo-=1
    return dict(m=m,lo=lo,hi=hi,lowCurve=reach(m,F(lo,D),True)[1],highCurve=reach(m,F(hi,D),False)[1])
def run():
    T=[grid(n,m)for n in [1,2,4,8,16]for m in range(n+1)]
    U=[cont(m)for m in range(1,9)]
    for row in T:
        if row['changed'] or (row['m']==3 and row['n']==16):print(row)
    for row in U:print('continuous',row['m'],row['lo']/D,row['hi']/D)
    Path('Strip44.json').write_text(json.dumps(dict(unit=D,grid=T,continuous=U),indent=1,default=str))
if __name__=='__main__':run()
