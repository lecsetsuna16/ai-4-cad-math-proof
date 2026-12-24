"""Independent replay of the primal grid covers and dual packing witnesses.
No strategy imports. A bad product center is arbitrary real, including welds and grid ties."""
from fractions import Fraction as F
from pathlib import Path
import json,csv
from math import floor,ceil
if not __debug__:raise RuntimeError
def witnesses(p,R):
    return [F(t)for t in p['packing']]if 'packing'in p else [F(p['miss'])]
def atoms(L,R,C):
    x=sorted({L,R,*[t for t in C if L<t<R]})
    return x+[(a+b)/2 for a,b in zip(x,x[1:])]
def check(p,job,W,H,t):
    n=2**p['b'];K=p['kind'];mode=job[-1]
    a=list(map(F,job[1:-1]));bits=1
    if K=='meter':
        L,g,noise,drift,e,d,bits=a
        assert L>0 and 0<g<t
        sides=[(t-g,t+g,False)]if mode=='hard'else[(t-g,t,True),(t,t+g,False)]
        def code(x):
            return max(0,min(2**bits-1,round(x/d)))if d else x
        def caps(x,y,op):
            high=code(x+noise+drift)
            return (y-noise-drift-(high+F(1,2))*d)/L if d else (y-x-2*(noise+drift))/L
        def clears(x,y,op,r):
            v=y-L*r-noise-drift;g0=code(x+noise+drift)
            if op and d:return min(2**bits-1,floor(v/d+F(1,2)))>g0
            return code(v)>g0 if not op else v>=g0
        cap=min(caps(*z)for z in sides)
        assert cap==F(p['radius']) and all(clears(*z,cap)for z in sides)==p['closed']
    else:
        rad,g,e,margin=a;s=e+g
        assert F(p['radius'])==rad-s and p['closed']==(mode=='closed')and margin==F(1,2)
    sizes=[];failed=False
    for axis,D in [('X',W),('Y',H)]:
        grid=[D*i/n for i in range(n+1)];res=p[axis];cuts=[]
        if K=='meter':
            left,right=F(0),D
            ends=[(max(0,x-e),min(D,x+e))for x in grid]
            for l,r in ends:cuts.extend((l+cap,r-cap))
            def hits(j,x):
                l,r=ends[j];radius=max(abs(x-l),abs(x-r))
                return all(clears(*z,radius)for z in sides)
        else:
            left,right=(F(5,4)-rad,3-rad)if axis=='X'else (rad,2-rad)
            cuts=[1+rad]
            for x in grid:cuts.extend([x-rad+s,x+rad-s])
            def hits(j,x):
                a=grid[j]
                # Work in the two physical masks rather than the inverse interval.
                low,high=x-rad,x+rad
                if axis=='X':
                    if a<=1+e or a>=F(7,2)-e:return False
                    if low<=1:low=0
                if mode=='closed':return low<=a<=high
                return low+g<a-e and a+e<high-g
        if 'miss'in res:
            q=F(res['miss'])
            assert left<=q<=right and not any(hits(i,q)for i in range(n+1))
            failed=True
            continue
        V=res['probes'];dual=witnesses(res,None)
        assert V and len(set(V))==len(dual)==len(V)
        assert all(left<=t<=right for t in dual)
        assert all(sum(hits(i,t)for t in dual)<=1 for i in range(n+1))
        # A finite atom is either a single event or an interval on which ALL tests
        # have the same truth value. Only events of selected tests are needed.
        ev=[1+rad]if K=='trim'else []
        for j in V:
            if K=='meter':l,r=ends[j];ev.extend((l+cap,r-cap))
            else:ev.extend((grid[j]-rad+s,grid[j]+rad-s))
        for t in atoms(left,right,ev):
            assert any(hits(i,t)for i in V),(p['name'],axis,t)
        sizes.append(len(V))
    N=None if failed else sizes[0]*sizes[1]
    assert p['N']==N
    assert p['wire']==(3+N*(2*p['b']+1+bits) if N and bits else None)
    assert p['synced']==(3+N*bits if N and bits else None)
def main():
    o=json.loads(Path('Jobs40.json').read_bytes());P=json.loads(Path('Plans40.json').read_bytes())
    U={(k,row[0],b):row for k in ('trim','meter')for row in o[k]for b in o['grid_depths']}
    for p in P:check(p,U.pop((p['kind'],p['name'],p['b'])),*map(F,o['domain_mm']),F(o['tau_um']))
    assert not U
    print('plans',len(P),'finite',sum(bool(u['N'])for u in P),'infeasible',sum(not u['N']for u in P))
if __name__=='__main__':main()
