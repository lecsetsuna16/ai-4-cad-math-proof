"""Exact multiaffine extrema and minimax descent over sum cells. No candidate solver imports."""
from functools import lru_cache
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import json
def DP(r,m,mode):
    B=2*m*r;N=1<<B
    # State (l,a,b) = lower endpoint of a sum minus 1, remaining side lengths, scaled by N.
    # Upper endpoint is included only when the sum minus 1 is 1.
    @lru_cache(None)
    def cost(T,b):
        if mode=='max':
            lo=max(x for x,a,t in T);hi=max(x+a+t for x,a,t in T)
            ok=(lo>N//(1<<m)*(-1) or hi<=N//(1<<m))
        else:
            d=N**r>>m;low=high=False
            for mask in product([0,1],repeat=r):
                u=prod(x+h*(a+t) for (x,a,t),h in zip(T,mask))
                closed=all(not h or x+a+t==N for (x,a,t),h in zip(T,mask))
                low|=u< -d or (u==-d and closed);high|=u>d or (u==d and closed)
            ok=not(low and high)
        if ok:return True
        if not b:return False
        for j,(x,a,t) in enumerate(T):
            if j and T[j]==T[j-1]:continue
            for u,v in {(a,t),(t,a)}:
                assert u%2==0
                w=u//2
                def child(i):
                    A=(x+i*w,min(v,w),max(v,w))
                    return tuple(sorted(T[:j]+(A,)+T[j+1:]))
                if all(cost(child(i),b-1) for i in [0,1]):return True
        return False
    T=((-N,N,N),)*r
    k=next(i for i in range(B+1)if cost(T,i))
    print('all binary choices',r,m,mode,k,cost.cache_info().currsize,flush=True)
    assert k==(B if mode=='max'else 2*(m+r-1))
def witness(R):
    r,m=R['r'],R['m'];T=list(map(lambda p:tuple(map(F,p)),R['source']))
    C=list(map(lambda p:tuple(map(F,p)),R['grid']))
    J={}
    for i,(x,y)in enumerate(T):
        J['x'+str(i)]=x;J['y'+str(i)]=y;J['P_%d_2'%(2*i+1)]=(x+y)/2
    a=[x+y-1 for x,y in T]
    u=prod(a) if R['objective']=='product'else max(a)
    assert abs(u)>=F(1,1<<m)
    for n,(x,y,z,w)in enumerate(C):
        i,j=divmod(n,3)
        assert (x,y)==(i,j)and w==F(4-(i%2),4)*F(4+j%2,4)
        h=1000*z-10*i*j
        if i%2 and j in (0,2):
            assert h==2+(T[i//2][0] if not j else sum(T[i//2])/2)
        elif i==j==0 and R['objective']=='product':assert h==5+u
        elif R['objective']=='max'and i%2==0 and i<2*r and j==0:assert h==5+a[i//2]
        else:assert h==2
    assert len(C)==3*(2*r+1)and F(R['peak'])==5+u
    for mode,A,b,d in R['history']:
        S={}
        for t,z in zip(A,b,strict=True):S[t]=S.get(t,'')+z
        assert all(int(v,2)==min(2**len(v)-1,J[t]*2**len(v)//1)for t,v in S.items())
        assert d==('pass' if u<0 else 'reject')
def run():
    D=json.loads(Path('Blocks47.json').read_bytes())
    for r in D:witness(r)
    print('net+prefix checks',len(D))
    for r,m in [(2,1),(2,2),(2,3),(3,2)]:
        for mode in ('product','max'):DP(r,m,mode)
if __name__=='__main__':run()
