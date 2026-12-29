"""Exact shared-order free-space bounds. Unit parameters. Piecewise polynomial or rational
evaluators and certified Lipschitz constants are caller obligations. Length in mm.
"""
from Curve54 import *
from bisect import bisect_left
from collections import deque
def gap(a,b):return mag([x-y for x,y in zip(a,b)])
def order(P,E,LP,LE,n=32,rates=None):
    """Minimax DP. Returns a verifiable monotone path and bounds for the infimum."""
    assert P and n>=2 and LP>=0 and LE>=0
    if rates:
        lo,hi=rates
        assert 0<lo<=1<=hi and (lo*n)%1==(hi*n)%1==0
        m=n*n;l=int(lo*n);h=int(hi*n)
    else:m=n
    A=[[f(Q(i,n)) for f in P] for i in range(n+1)]
    B=[E(Q(j,m)) for j in range(m+1)]
    assert all(type(x) in [int,Q] for row in A for v in row for x in v)
    assert all(type(x) in [int,Q] for v in B for x in v)
    parent={};prev={}
    for i in range(n+1):
        now={};window=deque()
        for j in range(0,m+1):
            key=i,j
            if key==(0,0):best=0;ps=None
            elif rates:
                z=j-l
                if z in prev:
                    while window and prev[window[-1]]>=prev[z]:window.pop()
                    window.append(z)
                while window and window[0]<j-h:window.popleft()
                if not window:continue
                best=prev[window[0]];ps=(i-1,window[0])
            else:
                best,ps=min([(v[t],(r,t)) for v,r,t in [(prev,i-1,j-1),(prev,i-1,j),(now,i,j-1)] if t in v])
            now[j]=max(best,max(gap(x,B[j]) for x in A[i]))
            parent[key]=ps
        prev=now
    a=n,m;path=[]
    while a!=None:
        i,j=a;path.append((Q(i,n),Q(j,m)));a=parent[a]
    path.reverse()
    z=prev[m]
    if rates:
        b=Q(LE,m)
        err=(Q(LP,n)+Q(LE*h,m))/2
        strict_map=path
    else:
        b=err=Q(LP+LE,2*n)
        # move all vertices strictly forward. Parameter lambda = 1/n²
        strict_map=[((1-Q(1,n*n))*x+Q(k,(len(path)-1)*n*n),
                     (1-Q(1,n*n))*y+Q(k,(len(path)-1)*n*n)) for k,(x,y) in enumerate(path)]
        err+=Q(LP+LE,n*n)
    assert strict_map[0]==(0,0) and strict_map[-1]==(1,1)
    assert all(x<u and y<v for (x,y),(u,v) in zip(strict_map,strict_map[1:]))
    if rates:assert all(lo*(u-x)<=v-y<=hi*(u-x) for (x,y),(u,v) in zip(strict_map,strict_map[1:]))
    return dict(n=n,m=m,lower_um=max(0,lower_um(z)-b*1000),upper_um=upper_um(z)+err*1000,
                nodes=len(parent),path=path,strict=strict_map,grid_squared=z)
def regression():
    # Each trace is a reparametrization of a line and its own error is zero.
    X=lambda x:(x,0,0)
    f=lambda t:X(t+t*(1-t)/2)
    g=lambda t:X(t-t*(1-t)/2)
    # A piece with dwell and endpoints: infimum zero in the strict model, not attained.
    pause=lambda t:X(min(1,2*t))
    # Positive fixed t error and an exact strictly monotone same-trace solution.
    cases={}
    for k,curves,L,r in [('individual',[f],Q(3,2),None),('joint',[f,g],Q(3,2),None),
          ('slope',[f],Q(3,2),(Q(1),Q(1))),('pause',[pause],2,None)]:
        N=32 if r else 64
        z=order(curves,X,L,1,N,r)
        exact=125 if k in ['slope','joint'] else 0
        assert z['lower_um']<=exact<=z['upper_um']
        print(k,'um',float(z['lower_um']),float(z['upper_um']))
        cases[k]=z
    return cases
if __name__=='__main__':regression()
