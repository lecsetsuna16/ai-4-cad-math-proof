"""Entire plane, arbitrary 7 sites. Signed radical comparisons on a realizable subset."""
from fractions import Fraction as Q
from math import lcm
from itertools import product
from pathlib import Path
from functools import lru_cache
import json
from Check46 import keep
from CheckFree44 import nonneg
def disks(Y,h):
    A=[]
    for x,y,a,b,c,L in Y:
        assert L>0 and min(a,b)>=0 and 2*max(a,b)<1 and 0<c<=Q(1,4)
        assert a+b==L*(x+y-1)+1 and 4<7-(4+c)/(1+a+b)<Q(19,4)
        for i,j in product(range(3),repeat=2):
            d=(L*x-a)*i+(L*y-b)*j+(1-L)*((i==2)+(j==2))
            assert abs(d)<=h*(1+(i*a+j*b)/2)
            if i==j and i in [0,2]:assert d==0
        assert Q(119,32)<=5+(L*(2*x-1)-c)/(1+a)<Q(159,32)
        u=max(0,x);v=max(0,y);assert keep((u,v))
        assert L*(2*x*u+2*y*v-u*u-v*v)-c>Q(1,100)*(1+a*u+b*v)
        A.append((x,y,c/L))
    return A
def masks(A):
    d=lcm(*(v.denominator for p in A for v in p))
    V=[(int(x*d),int(y*d),int(c*d*d))for x,y,c in A]
    R=[x*x+y*y-c for x,y,c in V];assert min(R)>0
    H=set()
    for i,(x,y,c)in enumerate(V):
        H.add(sum(1<<k for k,(u,v,w)in enumerate(V)if 2*(x*u+y*v)-w>=x*x+y*y))
        for j,(u,v,w)in enumerate(V[:i]):
            a=u-x;b=v-y;t=a*a+b*b
            p=w-c-2*(a*x+b*y);D=4*t*R[i]-p*p
            if not t or D<0:continue
            m=n=0
            for k,(l,r,g)in enumerate(V):
                f=l-x;e=r-y
                P=(c-g+2*(x*f+y*e))*t+p*(a*f+b*e)
                Q0=a*e-b*f
                m|=int(nonneg(P,Q0,D))<<k
                n|=int(nonneg(P,-Q0,D))<<k
            H.add(m);H.add(n)
    return H
def bits(x):
    while x:
        p=x&-x;yield p.bit_length()-1;x-=p
def impossible(H,Y,pr=False):
    M=[]
    for v in sorted(set(x&Y for x in H),key=int.bit_count,reverse=True):
        if not any(v&k==v for k in M):M.append(v)
    R={j:sum(1<<k for k,u in enumerate(M)if u>>j&1)for j in bits(Y)}
    order=sorted(R,key=lambda j:R[j].bit_count())
    @lru_cache(None)
    def branch(y,s):
        if not y:return False
        if not s:return True
        T=None;pack=0;u=0
        for j in order:
            if y>>j&1 and not R[j]&u:
                u|=R[j];pack+=1
                if T is None:T=R[j]
                if pack>s:return True
        A={M[i]&y for i in bits(T)}
        for q in sorted(A,key=int.bit_count,reverse=True):
            if not any(q!=w and q&w==q for w in A) and not branch(y^q,s-1):return False
        return True
    b=branch(Y,7)
    if pr:print(len(R),len(H),len(M),branch.cache_info(),b)
    return b
def check(p):
    V=json.loads(Path(p).read_bytes())
    H=masks(disks([tuple(map(Q,r))for r in V['nets']],Q(V['rho'])))
    assert impossible(H,2**len(V['nets'])-1,True)
if __name__=='__main__':check('NoSeven46.json')
