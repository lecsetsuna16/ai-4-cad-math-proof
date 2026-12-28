"""Exact separation test in the three-coordinate prefix model. No third-party modules."""
from fractions import Fraction as F
from math import isqrt
from functools import lru_cache
import sys,time

# s=3*D-p, l=A/(B*s), U=C/(E*(s-1)); maximize min(5-l,U-5)
# over integer s in [2D+1,3D]. It suffices to try both neighbors of l+U=10.
def fixed(d):
    opt=F(10);plan=None
    def improves(i,j,k):
        D=1<<i;m=1<<j;n=1<<k
        L,H=opt.numerator,opt.denominator
        best=0;den=1
        for t in range(n):
            v=(15*n+t)*m
            for b in range(m):
                u=(47*m+b)*n
                A=16*D*u;C=16*D*(u+n);B=u+v+m;E=u+v+n
                z=10*B*E;r=z+A*E+C*B
                base=(r+isqrt(r*r-4*z*A*E))//(2*z)
                for s in (max(2*D+1,min(3*D,base)),max(2*D+1,min(3*D,base+1))):
                    x=B*s;y=E*(s-1)
                    l=5*x-A;h=C-5*y
                    if h*x<l*y:l,x=h,y
                    if l*H>=x*L:return None
                    if l*den>best*x:best,den=l,x
        return F(best,den)
    plans=[(i,j,d-i-j) for i in range(d+1) for j in range(d-i+1)]
    plans.sort(key=lambda p:sum(w/(2**i)for i,w in zip(p,[26,1,3])))
    for p in plans:
        val=improves(*p)
        if val is not None: opt,plan=val,p
    return opt,plan

def adaptive_test(d,g):
    # Is adaptive worst risk STRICTLY BELOW g? At equality a leaf is not sufficient.
    P,H=g.numerator,g.denominator
    def mixed(a,b,c):
        t=1<<(a.bit_length()-1);m=1<<(b.bit_length()-1);n=1<<(c.bit_length()-1)
        u=(46*m+b)*n;v=(14*n+c)*m
        return (5*H-P)*(4*t-a)*(u+v+m)>=16*H*u*t and (5*H+P)*(4*t-a-1)*(u+v+n)<=16*H*(u+n)*t
    @lru_cache(maxsize=500000)
    def can(a,b,c):
        if not mixed(a,b,c):return True
        if a.bit_length()+b.bit_length()+c.bit_length()==d+3:return False
        for i in sorted(range(3),key=lambda j:((a,b,c)[j].bit_length()-(4.65,0,1.58)[j])):
            p=[a,b,c];p[i]*=2
            if not can(*p):continue
            p[i]+=1
            if can(*p):return True
        return False
    q=can(1,1,1)
    sz=can.cache_info().misses
    can.cache_clear()
    return q,sz
if __name__=='__main__':
    for d in range(int(sys.argv[1]),int(sys.argv[2])+1):
        start=time.perf_counter()
        v,p=fixed(d)
        test,sz=adaptive_test(d,v)
        print(d,v,float(v),p,test,sz,round(time.perf_counter()-start,2),flush=True)
        if test:break
