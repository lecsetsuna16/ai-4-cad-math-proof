"""Independent auditor. No synthesis code. Gaussian elimination, exact UV maximization,
exhaustive subset bitsets, and a separate search for the 79-column negative proof."""
from fractions import Fraction as F
from pathlib import Path
import json
from itertools import product,combinations
from functools import cache
import math
if not __debug__:raise RuntimeError("need assertions")
def read(k):return json.loads(Path(k+'44.json').read_bytes())
P=read("Problem")
assert P['weightCodes']==[['1','3/2']]*2 and P['Z00um']==['19/4','5']
assert P['old']==[dict(uv=[1,1],code=35,step='1/8',epsilon='5/16',rule='nearestEven')]
assert P['base']==['4*u','2*v','2*u*v/25']and P['degree']==[2,2]and P['threshold']==5
disks=[tuple(map(F,r))for r in P['holes']]
assert disks==[(F(1,4),F(1,4),F(1,16)),(F(3,4),F(1,2),F(1,12))]
def above(x,y):return all((x-u)**2+(y-v)**2>=r*r for u,v,r in disks)
def menu(n):
    return [(i/F(n),j/F(n))for i,j in product(range(1+n//2),repeat=2)
            if i+j and above(i/F(n),j/F(n))]
def basis(x,y):return (2*x,2*y,-1,x*x+y*y)
H=[(-1,0,0,0),(1,0,0,F(1,2)),(0,-1,0,0),(0,1,0,F(1,2)),(0,0,-1,0),(0,0,1,F(1,4)),
    (-3,-3,1,-1),(9,9,-4,7)]
def at(z,h):return sum(u*v for u,v in zip(z,h))-h[3]
def vertex(rows):
    a=[list(map(F,h))for h in rows]
    for i in range(3):
        j=next((j for j in range(i,3)if a[j][i]),None)
        if j is None:return
        a[i],a[j]=a[j],a[i];a[i]=[v/a[i][i]for v in a[i]]
        for j in range(3):
            if i!=j:a[j]=[v-u*a[j][i]for v,u in zip(a[j],a[i])]
    return tuple(y[-1]for y in a)
def vertices(qs,eligible=False):
    rows=H+[basis(*q)for q in qs];B=rows if eligible else H
    return {z for h in combinations(rows,3) if (z:=vertex(h))and all(at(z,x)<=0 for x in B)}
def positive(z,t,trim=True):
    x,y,c=z;u=x*(1-t/2);v=y*(1-t/2);r=u*u+v*v-c-t
    if r<=0:return False
    if trim:
        # Is the open violation disk centered at (u,v) entirely contained in a hole?
        for a,b,R in disks:
            k=(u-a)**2+(v-b)**2
            if k<R*R and R*R>=r+k and (R*R-r-k)**2>=4*r*k:return False
    return True
def vec(z):return tuple(F(x,z[3])for x in z[:3])
def witness(z,Q):return sum(1<<k for k,(u,v) in enumerate(Q) if 2*z[0]*u+2*z[1]*v-u*u-v*v>z[2])
def elements(x):
    while x:
        y=x&-x;yield y.bit_length()-1;x-=y
def need(C,budget):
    # Every smaller hitting list is impossible. Branch only on uncovered constraints.
    @cache
    def go(R,b):
        if not R:return False
        if b<=0 or R[0]==0:return True
        pack=0;v=0
        for c in R:
            if not c&v:
                v|=c;pack+=1
                if pack>b:return True
        for i in elements(R[0]):
            if not go(tuple(m for m in R if not m>>i&1),b-1):return False
        return True
    return go(tuple(sorted(set(C),key=lambda m:(m.bit_count(),m))),budget)
def fine():
    for rec in read('Fine'):
        n=rec['n'];Q=menu(n);t=F(rec['t']);J=rec['chosen'];C=[]
        for V in rec['lower']:
            z=vec(V)
            assert all(at(z,h)<0 for h in H) and positive(z,t)
            C.append(witness(z,Q))
        for (ids,count)in rec['trace']:
            assert len(set(ids))==len(ids) and all(0<=i<len(Q)for i in ids)
        if J is None:
            assert 0 in C;print('no plan at',n,t);continue
        assert len(set(J))==len(J) and [Q[i] for i in J]==[tuple(map(F,v))for v in rec['positions']]
        assert need(C,len(J)-1)
        V=vertices([Q[i]for i in J],True)
        assert V and not any(positive(z,t)for z in V)
        print('verified exact minimum',n,t,len(J),'upper vertices',len(V),'witnesses',len(C))
@cache
def sets(b,m):
    # Bit k = 1 iff subset k of b positions has exactly m elements.
    if not 0<=m<=b:return 0
    if not b:return 1
    return sets(b-1,m)|(sets(b-1,m-1)<<(1<<(b-1)))
def full():
    T=read('Atlas');D=T['den'];Q=menu(8)
    assert [tuple(map(F,q))for q in T['menu']]==Q and len(Q)==23
    assert all(at(vec(T['anchor']),r)<0 for r in H+[basis(*p)for p in Q])
    V=vertices(Q);V=sorted((z,witness(z,Q))for z in V)
    assert len(V)==T['vertices']and len({m for z,m in V})==T['masks']
    # Max loss for each violation pattern via exact rational tests at the two thresholds.
    width=1<<len(Q);all1=(1<<width)-1
    # block byte doubling is cheaper than repeated shifts of 8 million-bit numbers.
    on=[]
    for i in range(len(Q)):
        if i<3:on.append(int.from_bytes(bytes([[170,204,240][i]])*(width//8),'little'))
        else:on.append(int.from_bytes((b'\x00'*(1<<(i-3))+b'\xff'*(1<<(i-3)))*(width>>(i+1)),'little'))
    for j in range(24):assert sets(23,j).bit_count()==math.comb(23,j)
    stats=[]
    for lab in ['curve','mother','unscaled']:
        assert len(T[lab])==24
        hist={}
        for m,entry in enumerate(T[lab]):
            k,level,ids,lb=entry[:4];assert k==m and len(ids)==len(set(ids))<=m
            S=sum(1<<j for j in ids);assert 0<=S<1<<len(Q)
            if level not in hist:
                t=F(level)if lab=='unscaled'else F(level-1,D)
                if lab=='unscaled':
                    L=[c for (x,y,z),c in V if x*x+y*y-z>=t]
                else:L=[c for z,c in V if positive(z,t,lab=='curve')]
                # All 8,388,608 subsets live in the integer. A zero bit is an explicit obstruction.
                C=all1;seen=[]
                for t0 in sorted(set(L),key=int.bit_count):
                    if any(not p&~t0 for p in seen):continue
                    Z=0
                    for i in elements(t0):Z|=on[i]
                    C&=Z
                    if not C:break
                    seen.append(t0)
                hist[level]=next((k for k in range(24) if C&sets(23,k)),None)
            assert hist[level]==lb and (lb is None or lb>m)
            H0=[z for z,c in V if not c&S]
            if lab=='unscaled':
                assert max(x*x+y*y-z for x,y,z in H0)==F(level)
                level=entry[4]
            else:assert not any(positive(z,F(level,D),lab=='curve')for z in H0)
            if lab!='mother':
                assert not any(positive(z,F(level,D))for z in H0)
                assert any(positive(z,F(level-1,D))for z in H0)
            if lab=='curve':
                z=vec(T['worst'][m][1]);assert z in H0 and positive(z,F(level-1,D))
                stats.append(level)
        print('verified',lab,len(hist),'distinct optimal levels')
    for rec in T['targets']:
        t=F(rec['t']);cuts=[]
        for sel,v,m in rec['history']:
            z=vec(v);assert z in {z for z,_ in V} and positive(z,t)
            assert witness(z,Q)==m and not any(m>>k&1 for k in sel)
            assert all(any(r>>k&1 for k in sel)for r in cuts)
            cuts.append(m)
        s=rec['selected']
        if s<0:assert 0 in cuts
        else:
            assert need(cuts,s.bit_count()-1)and all(q&s or not positive(z,t) for z,q in V)
    print('PASS 23 directions, 2^23 subsets; optimal price/loss brackets for all budgets')
if __name__=='__main__':full();fine()
