"""Constraint graph and zero padding for any finite number of rows/columns.
Rows contain +, -, 0. Inequalities carry rational normals. Failure means
'no completion of this kind', not failure of the measurement."""
from itertools import permutations,product
from fractions import Fraction as F
import json
from pathlib import Path
if not __debug__:raise RuntimeError("need assertions")
def fit(signs,normals):
    m=len(signs);n=len(signs[0])
    assert all(len(s)==n and set(s)<=set('+-0') for s in signs)
    G=[[]for j in range(n)]
    for a in normals:
        assert len(a)==n
        J=[i for i,b in enumerate(a) if b]
        if len(J)>2:return None,'support>2'
        if len(J)<2:continue
        j,k=J;flip=int(a[j]*a[k]>0)
        G[j].append((k,flip));G[k].append((j,flip))
    seen={};ans=[None]*n
    for j in range(n):
        if j in seen:continue
        seen[j]=0;comp=[j]
        for v in comp:
            for w,d in G[v]:
                r=seen[v]^d
                if w in seen and seen[w]!=r:return None,'inconsistent-reflection'
                if w not in seen:
                    seen[w]=r;comp.append(w)
        needed=[set(),set()]
        for k in comp:
            for i,s in enumerate(signs):
                if s[k]!='0':needed[int(s[k]=='-')^seen[k]].add(i)
        if any(len(g)>1 for g in needed):return None,'owner-disagreement'
        candidates=(p for p in permutations(range(m),2) if all(not U or i in U for i,U in zip(p,needed)))
        chosen=next(candidates,None)
        if chosen is None:return None,'no-distinct-owners'
        for k in comp:ans[k]=chosen[::-1] if seen[k] else chosen
    return tuple(ans),'certified'

# Direct elimination for arbitrary rational open/closed linear inequalities
# (a dot x <= b if strict is false, < b otherwise). Kept small on purpose.
def find(rows,n):
    if not n:
        return [] if all(b>0 or b==0 and not op for a,b,op in rows) else None
    rest=set();lo=[];hi=[]
    for a,b,op in rows:
        if not a[-1]:rest.add((tuple(a[:-1]),b,op));continue
        # bound x_last by d dot previous + e
        t=(tuple(-v/a[-1] for v in a[:-1]),b/a[-1],op)
        (hi if a[-1]>0 else lo).append(t)
    for (a,b,e),(c,d,f) in product(lo,hi):
        rest.add((tuple(x-y for x,y in zip(a,c)),d-b,e or f))
    x=find(rest,n-1)
    if x is None:return None
    def values(G):
        return [sum(k*t for k,t in zip(a,x))+b for a,b,_ in G]
    l=max(values(lo),default=None);h=min(values(hi),default=None)
    t=(l+h)/2 if l!=None and h!=None else l+1 if l!=None else h-1 if h!=None else F(0)
    x=x+[t]
    assert inside(rows,x)
    return x
def inside(rows,x):
    for a,b,op in rows:
        t=sum(k*v for k,v in zip(a,x))
        if t>b or op and t==b:return False
    return True
def leak(owners,m,facets):
    # None denotes no loss owner: keep the starting coordinate.
    d=len(owners);Z=(F(0),)*d
    facets=[(tuple(map(F,a)),F(b),op) for a,b,op in facets]
    if find(facets,d) is None:return 'empty'
    source=[(a+Z,b,op) for a,b,op in facets]+[(Z+a,b,op) for a,b,op in facets]
    for up in product([0,1],repeat=d):
        base=source.copy()
        for i,s in enumerate(up):
            z=tuple(F((2*s-1)*(i==j)) for j in range(d))
            base.append((z+tuple(-v for v in z),F(0),False))
        for lam in product([0,1],repeat=m):
            sel=[0 if g[v] is None else lam[g[v]] for g,v in zip(owners,up)]
            if not any(sel) or all(sel):continue
            for i,(a,b,op) in enumerate(facets):
                out=tuple(-x*(1-j) for x,j in zip(a,sel))+tuple(-x*j for x,j in zip(a,sel))
                z=find(base+[(out,-b,not op)],2*d)
                if z is None:continue
                x,y=z[:d],z[d:];w=[(y if s else x)[j] for j,s in enumerate(sel)]
                assert inside(facets,x) and inside(facets,y) and not inside(facets,w)
                return dict(x=x,y=y,progress=lam,mixed=w,row=i)
    return None
def strip(e,w=F(1,32),op=False):
    return [((1,0),1,False),((-1,0),1,False),((0,1),1,False),((0,-1),1,False),
        ((1,-e),w,op),((-1,e),w,op)]
def signs_from(P,m):
    return [''.join('+' if i==a else '-' if i==b else '0' for a,b in P) for i in range(m)]
def test():
    out=[];edges=list(permutations(range(3),2))
    for e,w,op in [(1,F(1,32),False),(-1,F(1,32),False),(1,F(1,32),True),(1,0,False)]:
        S=strip(e,w,op)
        for a,b in product(edges,repeat=2):
            sol,why=fit(signs_from([a,b],3),[t[0] for t in S])
            bad=leak([a,b],3,S)
            assert (sol is None)==bool(bad)
            out.append([e,w,op,a,b,why,bad])
    e=[(0,1),(2,1)]
    T=strip(1);assert leak(e,3,T)
    print(len(out),'rational LP checks',sum(not v[-1] for v in out),'closed')
    # redundant opposite constraint on box, strict clipped vertex, one-sided nonproduct
    R=strip(1,2)
    assert leak(e,3,R)==None
    assert leak(e,3,strip(1,2,True))
    assert leak(e,3,strip(1,0,True))=='empty'
    T1=[((-1,0),0,False),((0,-1),0,False),((1,1),1,False)]
    assert leak([(0,None),(1,None)],2,T1)==None
    # fixed proper subspace, dense relation redundant
    P=strip(1,0)+[((1,0),0,False),((-1,0),0,False)]
    assert leak(e,3,P)==None
    # pairwise graph with three columns
    assert fit(['++0','--+','00-'],[(1,-1,0)])[0]==((0,1),(0,1),(1,2))
    assert fit(['++0','--+','00-'],[(1,-1,0),(0,1,-1)])[0]==None
    Path('Closure34.json').write_text(json.dumps(out,default=str))
if __name__=='__main__':test()
