"""Geometry behind the sharp support width and the continuous J-only family."""
from Table38 import *
from itertools import combinations
from Cuts38 import separate
from collections import Counter
def positions(n):
    r=Q(1,8*n)
    return r,[(Q(2*i+1,2*n),Q(1,2))for i in range(n)]
def gate(x,y,C,r):
    s=r/8
    if min(x,y,1-x,1-y)<s:return 0
    return int(all(max(0,abs(a-x)-s)**2+max(0,abs(b-y)-s)**2>=r*r for a,b in C))
def qualify(n):
    M=holes(n);r,C=positions(n)
    # All possible hole centres are vertically separated by 3r within
    # a site and horizontally by 8r between sites.
    assert r+3*r<Q(1,2) and 2*(r+r/8)<3*r and 2*(r/2)**2<r*r
    S=[(x,y+3*r) for x,y in C]
    samples=C+S+[(Q(1,3),Q(1,8)),(Q(0),Q(0))]
    ans=[[gate(x,y,[C[j] if j+1==h else S[j] for j in range(n)],r)
          for h in range(n+1)]for x,y in samples]
    assert ans[:n]==[list(a.responses) for a in M.actions]
    assert ans[n:2*n]==[[1-z for z in b]for b in ans[:n]]
    assert len(set(map(tuple,ans)))==2*n+2
    for h in range(n+1):
        for v in [Q(-1,10),Q(1,10)]:
            H=[(6 if h==0 or h==i+1 else 4)+v for i in range(n)]
            weights=[w/(10-w)for w in H]
            assert all(w>0 for w in weights)
            values=[10*w/(1+w)for i,w in enumerate(weights)if i+1!=h]
            assert (max(values)>5)==M.labels[h]
    return dict(n=n,r=r,sites=C,signatures=ans,price=n)
def width(n,check=True):
    d=Q(5,n+1);l=[(i,j) for i in range(1,n+1)for j in range(n+1)if i!=j]
    def code(w):
        i,j=w;return [i+(n+1)*(k==j) for k in range(1,n+1)]
    m=select_actions(['q'+str(i+1)for i in range(n)],[1]*n,l,lambda w:w[1]!=0,code)
    for w in l:
        for j in code(w):
            for e in [-d/8,d/8]:
                h=j*d+e;t=h/(10-h)
                assert t>0 and 10*t/(1+t)==h and (h>5)==(j>n)
                for err in [-d/8,d/8]:assert round((h+err)/d)==j
        if w[1]:
            p=code((w[0],0))
            assert [j+1 for j,(a,b)in enumerate(zip(p,code(w)))if a!=b]==[w[1]]
    P=[sum(1<<k for k,w in enumerate(l) if w[0]!=i+1)for i in range(n)]
    assert all(x.bit_count()==(n-1)*n for x in P)
    def splits(S):
        return any(all((P[i]>>x)&1 for x in S) and len({a.responses[x] for x in S})>=2
                   for i,a in enumerate(m.actions))
    count=0
    if check:
        for k in range(2,n):
            for S in combinations(range(len(l)),k):
                if len(set(m.labels[x] for x in S))>1:
                    count+=1;assert splits(S)
    W=[l.index((i,0))for i in range(1,n+1)];W[0]=l.index((1,2))
    assert not splits(W) and len({m.labels[x]for x in W})==2
    assert not set.intersection(*[set(range(1,n+1))-{i}for i in range(1,n+1)])
    # A single global ordering at budget n succeeds.
    plan,bad=separate(m,[m.all]*n,Counter());assert not bad
    return dict(k=n-1,rows=len(l),step=d,checked_mixed=count,obstruction=[l[x]for x in W],
                charges=n,policy=plan)
if __name__=='__main__':
    j=dict(width=[width(n)for n in (3,4,5)],trim=[qualify(n)for n in [6,9]])
    print('PASS',[(z['k'],z['rows'],z['checked_mixed'])for z in j['width']],
       [(z['n'],len(z['signatures']))for z in j['trim']])
    save('Tight38.json',j)
