"""R38 independent stress test: fixed row portfolios vs all policies.
Python 3.11+, no project imports. Unit-cost read-only coordinate tests.
"""
from functools import lru_cache
from itertools import combinations, product
from math import comb
from fractions import Fraction as F
if not __debug__:raise RuntimeError("enable assertions")

def family(m,k,g):
    assert 1<=k<m and g in (1,2)
    I=range(m)
    if g==1:groups=[set(I)]
    else:
        assert 2*k<=m
        groups=[set(range(m//2)),set(range(m//2,m))]
    rows=[]
    for b,U in enumerate(groups):
        rows.append(((3+b,)*m,0))
        for S in combinations(I,k):
            if U.intersection(S):
                rows.append((tuple(3+b if i in S else 6 for i in I),1))
    return rows

def solver(rows):
    m=len(rows[0][0]);allrows=(1<<len(rows))-1
    bad=sum(y<<i for i,(_,y)in enumerate(rows));Q=[]
    for j in range(m):
        by={}
        for i,(x,_) in enumerate(rows):by[x[j]]=by.get(x[j],0)|(1<<i)
        Q.append(tuple(by.values()))
    def pure(S):return S&bad in (0,S)
    @lru_cache(None)
    def solve(S,d):
        if pure(S):return True
        if d==0:return False
        for q in Q:
            pieces=[S&v for v in q if S&v]
            if len(pieces)>1 and all(solve(T,d-1) for T in pieces):return True
        return False
    def hindsight(i):
        others=(allrows^bad) if rows[i][1] else bad
        masks=[next(v for v in q if v&(1<<i))for q in Q]
        for k in range(m+1):
            for tests in combinations(masks,k):
                S=others
                for v in tests:S&=v
                if not S:return k
        raise AssertionError()
    return allrows,solve,hindsight

def check_bound(rows,k):
    # Products of degree <= k, omitting one indicator per column.
    terms=[1]+[0]*k
    for column in zip(*(x for x,_ in rows)):
        choices=len(set(column))-1
        for j in range(k,0,-1):
            terms[j]+=choices*terms[j-1]
    assert len(rows)<=max(2,sum(terms))
    if len(rows)>2:
        # Each leave-one-out tree must flip precisely its deleted label.
        y=[t for _,t in rows]
        if sum(y)<2:y=[1-t for t in y]
        pos=[i for i,t in enumerate(y) if t]
        assert len(pos)>=2
        for j,t in enumerate(y):
            assert sum(t^(i==j) for i in pos)==(len(pos)-1)*t

def check(m,k,g):
    rows=family(m,k,g)
    size=1+comb(m,k) if g==1 else 2+2*comb(m,k)-comb(m//2,k)-comb(m-m//2,k)
    assert len(rows)==len(set(rows))==size
    full,solve,h=solver(rows)
    assert not solve(full,k) and solve(full,k+1)
    assert all(solve(full^(1<<i),k) for i in range(size))
    check_bound(rows,k)
    off=max(map(h,range(size)))
    assert off==(k if g==2 else k+1)
    print('tests',m,'budget',k,'groups',g,'required rows',size,'hindsight',off,
          'online',k+1,'all one-row deletions pass')
    # Center-to-peak conversion and the physical separation at 100 mm scale.
    for H in (3,4,6):
        w=F(H,10-H)
        assert w>0 and 10*w/(1+w)==H
        for v in (-F(1,20),F(1,20)):assert round(H+v)==H
    assert 100*F(1,32*m)>F(1,10)

def boolean_tiny():
    # A missing binary input or either class label. Includes partial truth tables.
    for m in (1,2,3):
        points=list(product((0,1),repeat=m))
        count=0;largest=[0]*m
        for labels in product((-1,0,1),repeat=len(points)):
            if 0 not in labels or 1 not in labels:continue
            rows=[(x,t)for x,t in zip(points,labels) if t>=0]
            count+=1
            full,solve,_=solver(rows)
            for k in range(m):
                if solve(full,k):continue
                if all(solve(full^(1<<i),k)for i in range(len(rows))):
                    check_bound(rows,k)
                    largest[k]=max(largest[k],len(rows))
        print('binary dimensions',m,'mixed partial tables',count,'maximal minimal sizes',largest)
if __name__=='__main__':
    for m,k in [(4,2),(6,2),(6,3),(8,2),(8,3),(10,2),(10,3)]:
        for g in (1,2):check(m,k,g)
    boolean_tiny()
