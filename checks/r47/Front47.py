"""Independent exact numerator tests for the three-channel prefix problem.
No imports from the review programs, no future labels. All units in um."""
from fractions import Fraction as F
from pathlib import Path
from math import gcd
import csv,json,sys
if not __debug__:raise RuntimeError('enable assertions')
def order(d=(0,0,0)):
    # heights, shared weight, interior knot. Last channel's physical index runs backwards.
    return max(range(3),key=lambda i:F((80,1,3)[i],1<<d[i]))
def plan(b):
    d=[0]*3
    for j in range(b):
        d[order(d)]+=1
    return tuple(d)
def margin(b):
    i,j,k=plan(b);X,Y,Z=1<<i,1<<j,1<<k
    p,q=0,1;seen=0;checks=0;peak=None
    def col(l,r):
        nonlocal p,q,seen,peak,checks
        a=(47*Y+l)*Z;s=a+(16*Z-r)*Y;t=s+Z-Y
        H=16*X*a;K=16*X*(a+Z)
        checks+=1
        # If the open interval between two decision surfaces is empty no height bin conflicts.
        if 2*Y<=Z and p*64*Y>=q and s*t*(25*q*q-p*p)+q*(K*s*(5*q-p)-H*t*(5*q+p))<=0:
            return False
        seen+=1
        # Find the first integer height index where l+U >= 10, by sign bisection.
        L,R=0,X
        while L<R:
            m=(L+R)//2;d=s*(3*X-m);e=t*(3*X-m-1)
            if H*e+K*d>=10*d*e:R=m
            else:L=m+1
        for u in [L-1,L]:
            if not 0<=u<X:continue
            d=s*(3*X-u);e=t*(3*X-u-1)
            v,w=5*d-H,K-5*e
            if v*e>w*d:v,d=w,e
            if v*q>p*d:
                g=gcd(v,d);p,q=v//g,d//g;peak=(u,l,Z-1-r)
        return True
    used=0
    # An initial ray provides a good feasible lower bound before scanning the triangle.
    for l in range(Y):
        if not col(l,0):break
        used=l+1
    if Z>1:
        for l in range(used):
            if not col(l,1):break
            for r in range(2,Z):
                if not col(l,r):break
    assert peak is not None
    return [b,i,j,k,str(F(p,q)),float(F(p,q)),*peak,Y*Z,checks,seen]
def run():
    rows=[margin(b)for b in range(34)]
    with open('Budget47.csv','w',newline='')as f:
        w=csv.writer(f);w.writerow(['B','h','w','r','gamma','decimal_um','ph','pw','pr','pairs','checked_columns','height_bisections']);w.writerows(rows)
    for i in (0,1,2,7,14,19,25,30,33):print(*rows[i])
    print('totals',*[sum(r[t]for r in rows)for t in (-3,-2,-1)])
if __name__=='__main__':run()
