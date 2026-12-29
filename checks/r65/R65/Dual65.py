"""Exact 154 independent one-row witnesses for the (6,6) table."""
from math import comb
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from functools import lru_cache
import json
root=Path(__file__).resolve().parent
def c(n,k):return comb(n,k) if 0<=k<=n else 0
@lru_cache(None)
def moment(q,a,b):
    n=6+q
    def at(i,j):
        # Distinct slots for the a powers in u and b powers in v.
        t=max(0,i+j-n)
        return Q(sum(c(t,l)*c(i-t,a-l)*c(j-l,b) for l in range(a+1)),c(n,a)*c(n-a,b))
    return [at(i,j) for i,j in product(range(n+1),repeat=2)]
def intervals(q):
    assert q==6
    n=12
    for i in range(6):
        m=n-i
        for j in range(m):
            if i==0 and j==6:continue
            r=min(j,m-j)
            assert r<6
            g={r:-1,r+1:m-r};x=Q(1,2*(m-r))
            if r!=j:
                g={l:(-1)**l*sum(a*c(h,l) for h,a in g.items()) for l in range(r+2)}
                x=1-x
            yield False,i,g,x
    for j in range(6,12):
        for i in range(12-j):
            if j==6 and not i:continue
            r=12-i-j;assert r<6
            g={r:-1,r+1:12-i-r};x=Q(1,2*(12-i-r))
            g={l:(-1)**l*sum(a*c(h,l) for h,a in g.items()) for l in range(r+2)}
            yield True,i,g,1-x
    yield True,0,{0:11,1:-12},Q(23,24)
def make(q):
    n=q+6;D=[]
    for vert,j,g,x in intervals(q):
        y=sum(w*x**l for l,w in g.items())
        assert y<0 and 0<x<1
        U=[(j,l,w) if vert else (l,j,w) for l,w in g.items()]
        z=[sum(a*k for a,(_,_,k) in zip(col,U)) for col in zip(*(moment(q,a,b) for a,b,w in U))]
        a,b=(j+1,0) if vert else (0,j+1)
        base=moment(q,a,b);cap=max([Q(0)]+[-w/v for w,v in zip(z,base) if v])
        U.append((a,b,cap));R=[w+cap*v for w,v in zip(z,base)]
        scale=max(Q(1),max(R));H=[]
        for l,t in product(range(7),range(q+1)):
            h=sum(w*Q(c(l,a)*c(t,b),c(6,a)*c(q,b)) for a,b,w in U)
            H.append(1-2*h/scale)
        eta=min(Q(1,2),-y/(2*(cap+1)))
        X,Y=(eta,x) if vert else (x,eta)
        G=[i for i,r in enumerate(R) if r<0]
        assert G
        D.extend([[X,Y,H,G],[1-X,1-Y,H[::-1],[(n+1)**2-1-i for i in G]]])
    assert len(D)==154
    return D
if __name__=='__main__':
    W=make(6)
    assert all(len(x[-1])==1 for x in W) and len({x[-1][0] for x in W})==154
    (root/'witness6.json').write_text(json.dumps(W,default=str,separators=(',',':')),encoding='ascii')
    print('distinct forced',len(W))
