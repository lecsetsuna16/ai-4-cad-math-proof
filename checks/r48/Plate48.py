"""Exact prefix minimax by existential elimination. No R47 imports."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import json

def audit(m, poles):
    # Original integers scaled by N. SO/2 integer endpoints. +/-1 flags an open
    # endpoint after doubling. This is an order representation, not discretization.
    depth = m+1 if poles else 2*m
    N = 3 << (depth+2)
    T = 5*N//3
    eps = 3*N//(4 << m)
    cuts=(T-eps,T+eps)
    @lru_cache(None)
    def labels(cell):
        # fields x,y,z or c,a,b. Integers are binary prefixes with leading sentinel.
        (x,X),(y,Y),(z,Z)=[((i-k)*N//k,(i-k+1)*N//k)
                           for i in cell for k in [1<<(i.bit_length()-1)]]
        high=2*X-(X<N)
        if not poles:
            # Existential good and existential bad, possibly different origins.
            g=max(x,N+z-cuts[0]) <= min(X,cuts[0]-y)
            if X==max(x,N+z-cuts[0]) and X<N:g=False
            b=(high+2*Y-(Y<N)>=2*cuts[1] or 2*(N-x)+2*Z-(Z<N)>=2*cuts[1])
        else:
            def can(i):
                # intervals for A=2a, B=2b, scaled by 2N, clipped to each label
                a,A,b,B=4*y,4*Y-(Y<N),4*z,4*Z-(Z<N)
                if not i:A=min(A,2*cuts[0]);B=min(B,2*cuts[0])
                if i==1:a=max(a,2*cuts[1])
                if i==2:b=max(b,2*cuts[1])
                lo=max(2*x,a-2*N,2*N-B)
                hi=min(high,A,4*N-b)
                # A lower x bound has an open flag +1 when odd, upper -1.
                return a<=A and b<=B and lo<=hi
            g=can(0)
            b=can(1) or can(2)
        return int(g)+2*int(b)
    @lru_cache(None)
    def wins(s,r):
        if labels(s)!=3:return True
        if r==0:return False
        # order affects runtime only
        for j in sorted(range(3),key=lambda j:s[j].bit_length()):
            def child(bit):
                return s[:j]+(2*s[j]+bit,)+s[j+1:]
            if wins(child(0),r-1) and wins(child(1),r-1):return True
        return False
    top=(1,1,1)
    result=[wins(top,r) for r in (depth-1,depth)]
    assert result==[False,True]
    assert labels(top)==3
    return dict(menu='cab' if poles else 'xyz',m=m,gamma_um=str(Q(eps,N)),
        depth=depth,win_at_minus_one_and_at=result, states=wins.cache_info().currsize,
        unique_boxes=labels.cache_info().currsize,cache_hits=wins.cache_info().hits)

def residual(x,y,z):
    return max(x+y,1-x+z)-Q(5,3)

def code(t,k):
    return min((1<<k)-1,int(t*(1<<k)))

def run():
    r=[audit(m,p) for m in (6,7,8) for p in (0,1)]
    counts=[0,0,0]
    for x,y,z in product([Q(i,12) for i in range(13)],repeat=3):
        s=Q(1,12)+(x+y)/4;t=Q(1,12)+(1-x+z)/4
        f=residual(x,y,z)
        assert (4*s-Q(1,3)-x,4*t-Q(4,3)+x)==(y,z)
        inc=bool(code(s,1) or code(t,1))
        dec=not (code(1-s,1) and code(1-t,1))
        assert (inc,dec)==(f>=0,f>0)
        counts[(f>0)-(f<0)+1]+=1
    # Multi-threshold simultaneous-summary clique: W=1/6.
    bulk=[]
    for m in (6,7,8):
        g=Q(3,4<<m)
        lo,hi=Q(5,3),Q(11,6)
        sources=[lo-g+2*g*i for i in range((hi-lo)//(2*g)+2)]
        levels=[s+g for s in sources[:-1]]
        assert all(lo<=t<=hi for t in levels)
        assert all(residual(1,s-1,0)==s-lo and 1<=s<=2 for s in sources)
        bulk.append(dict(m=m,packing=len(sources),free_bits=(len(sources)-1).bit_length()))
    return dict(exact=r,equality_grid_neg_zero_pos=counts,continuum=bulk)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions enabled')
    print(json.dumps(run(),indent=2))
