"""Continuous four-variable panel. Fixed original prefix menu. Exact integer subdivision."""
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from pathlib import Path
import json,time
if not __debug__:raise RuntimeError
# Each tuple is given in 1/M um units.
M=5*1024
low=(0,0,-2*M,-2*M);high=(31*M//5,31*M//5,22*M//5,22*M//5)
def half(U):
    a,b,c,d=U
    return (8*a,4*(a+b),2*(a+2*b+c),a+3*b+3*c+d)
def quarter(X):
    V=[(half(t),half(t[::-1])[::-1])for t in zip(*X)]
    for s in (0,1):
        U=list(zip(*(r[s]for r in V)))
        yield tuple(half(t)for t in U)
        yield tuple(half(t[::-1])[::-1]for t in U)
def tensor(a,w):
    # w in 1/4096 units; longitudinal, transverse and denominator.
    L,H=[],[]
    for i in range(4):
        x=[];y=[]
        for j in range(4):
            c=(i-1)+2*(j-1)
            if 1<=i<=2 and 1<=j<=2:x.append(20*a[c]*4096);y.append(20*M*4096)
            else:x.append(0);y.append(20*M*w)
        L.append(tuple(x));H.append(tuple(y))
    return tuple(L),tuple(tuple(x//20*(1 if (i+j)%2==0 else -1)for j,x in enumerate(r))for i,r in enumerate(L)),tuple(H)
def rows(V):
    return zip(*(sum(tuple(r),())for r in V))
def test(z,t):
    a,b,w=z
    return 4*((3*w+a)**2+b*b)-t*t*w*w
def legal(i,j,d):
    return min((4*i-s*d)**2+(4*j-s*d)**2 for s in [1,3])*16>=d*d
@lru_cache(None)
def gate(a,w,t):
    todo=[('',0,0,1,tensor(a,w))];leaves=[];fail=False
    while todo:
        name,i,j,d,V=todo.pop()
        if all(test(v,t)<0 for v in rows(V)):
            leaves.append(name);continue
        for p,q in product((0,1),repeat=2):
            z=[v[3*p][3*q]for v in V]
            if test(z,t)>0 and legal(i+p,j+q,d):return (1,(i+p,j+q,d))
        if d==128:
            fail=True;continue
        for k,Q in enumerate(zip(*(quarter(B)for B in V))):
            todo.append((name+str(k),2*i+k//2,2*j+k%2,d*2,Q))
    return (0,None)if fail else (-1,leaves)
def bounds(i,word):
    d=16*M>>(len(word));a=d*int(word or '0',2)-2*M
    return max(low[i],a),min(high[i],a+d),a+d>high[i]
def parts(state):
    return tuple(zip(*(bounds(i,v)for i,v in enumerate(state))))
def nxt(s,i,d):
    return s[:i]+(s[i]+str(d),)+s[i+1:]
def valid(i,word):
    a,b,c=bounds(i,word)
    return a<b or (a==b and c)
def cap(s):
    # Exclude one class, conditional on a truthful reply and the promise.
    L,U,_=parts(s)
    if gate(L,4096,9)[0]==1:return 'reject'
    if gate(U,3968,11)[0]==-1:return 'accept'
    return None
def refute(s,w):
    L,U,C=parts(s)
    high0=tuple(v-(not c)for v,c in zip(U,C))
    if gate(L,w,9)[0]==-1 and gate(high0,w,11)[0]==1:return (L,high0)
    return None
def search(lower=False,w=4032,levels=4):
    @lru_cache(None)
    def visit(s,r):
        if lower:
            y=refute(s,w)
            if y is None:return True,'unknown'
            if r==0:return False,{'pair':y}
        else:
            z=cap(s)
            if z:return True,z
            if r==0:return False,None
        tried=[]
        piv=sorted([i for i,u in enumerate(s)if len(u)<levels],
                   key=lambda i:(len(s[i]),i))
        for i in piv:
            bits=[v for v in (0,1)if valid(i,s[i]+str(v))]
            yes={}
            for v in bits:
                a,b=visit(nxt(s,i,v),r-1)
                if not a:
                    if lower:tried.append((i,v,b))
                    break
                if not lower:yes[v]=b
            else:return True,{'ask':i,'next':yes}if not lower else 'unknown'
        if lower and not piv:return False,{'pair':y}
        return False,{'all':tried}if lower else None
    return visit
def pilot():
    root=('',)*4
    for sense in (False,True):
        q=search(sense);t=time.perf_counter()
        for r in range(9,17):
            a,b=q(root,r);print(sense,r,a,q.cache_info(),gate.cache_info(),round(time.perf_counter()-t,2),flush=True)
            if a:break
if __name__=='__main__':pilot()
