from fractions import Fraction as Q
from collections import Counter
from math import comb
from pathlib import Path
import json
assert __debug__
D=json.loads(Path(__file__).with_name('loops.json').read_bytes())
inc=Counter(x for L in D['loops'].values() for x in L)
assert len(inc)==10 and all(inc[e+s]==1 for s in '+-' for e in ('bot','mid','top','seamLow','seamUp'))
def check(lev,ring):
    assert len(ring)==4
    for i,C in enumerate(ring):
        assert len(C)==4 and all(Q(v[-1])>0 for v in C)
        for j in range(4):
            t=Q(j,3);x,y=1-t*t,2*t
            for _ in range(i):x,y=-y,x
            w=1+t*t;z=w*((1-t)*lev[i]+t*lev[(i+1)%4])/1000
            assert [sum(comb(3,k)*t**k*(1-t)**(3-k)*Q(h) for k,h in enumerate(r)) for r in zip(*C)]==[x,y,z,w]
        assert all(Q(x)==2*Q(y) for x,y in zip(C[-1],ring[(i+1)%4][0]))
def pair(i,d,r):
    a=i//4;b=(a+1)%4
    return [(a,b,d[a]+r[a]),(b,a,r[a]-d[a]),(0,a,4),(a,0,4)][i%4]
assert len(D['cases'])==5
for k,j in enumerate(D['cases']):
    p=j['proof'];d=j['d'];r=list(map(Q,j['r']))
    if 'negative' in p:
        C=[pair(i,d,r) for i in p['negative']]
        assert all(x[1]==y[0] for x,y in zip(C,C[1:]+C[:1]))
        assert sum(x[2] for x in C)<0
        assert k<2
        print('negative cycle',k,sum(x[2] for x in C))
    else:
        v=list(map(Q,p['levels']))
        assert v[0]==0 and max(map(abs,v))<=4
        assert all(abs(v[(i+1)%4]-v[i]-d[i])<=r[i] for i in range(4))
        check(v,p['middle']);print('closed',k,v)
        if k in (3,4):assert v==[0,1,2,3]
# Independent four-link enumeration on the integer data. Check no change of protected links.
from itertools import product
for costs in [[1]*4,[0,0,0,1]]:
    B=[]
    for a,b,c in product(range(-4,5),repeat=3):
        V=[0,a,b,c,0];A=[abs(y-x-1) for x,y in zip(V,V[1:])]
        if all(z==0 or q for z,q in zip(A,costs)):B.append(max(A))
    assert min(B)==4//sum(costs)
# Each seam is a real edge with two distinct coedge occurrences on its band.
from collections import defaultdict
chains={name:[((name,j),(name,(j+1)%4)) for j in range(4)] for name in ['bot','mid','top']}
for k,a,b in [('seamLow','bot','mid'),('seamUp','mid','top')]:
    chains[k]=[((a,0),(b,0))]
def topology(loops):
    link=defaultdict(list);usage=defaultdict(list)
    for L in loops.values():
        seq=[]
        for op in L:
            pairs=chains[op[:-1]]
            for (a,b) in (pairs if op[-1]=='+' else [(b,a) for a,b in pairs[::-1]]):
                key=tuple(sorted((a,b)));usage[key].append((a,b));seq.append((a,b,key))
        for (a,b,k),(u,v,h) in zip(seq,seq[1:]+seq[:1]):
            assert b==u
            link[b].append((k,h))
    assert (len(link),len(usage),len(loops))==(12,14,4)
    for L in usage.values():assert len(L)==2 and L[0]==L[1][::-1]
    for v,L in link.items():
        adj=defaultdict(list)
        for a,b in L:adj[a].append(b);adj[b].append(a)
        assert all(len(t)==2 for t in adj.values())
        todo=[next(iter(adj))];seen=set()
        while todo:
            z=todo.pop()
            if z not in seen:seen.add(z);todo.extend(adj[z])
        assert len(seen)==len(adj)
topology(D['loops'])
try:topology(dict(D['loops'],floor=['bot+']))
except AssertionError:pass
else:raise AssertionError
# jets radius 1 + k v^2(1-v) on [0,1] above z=0
for k in [Q(0),Q(1,10)]:
    c=(1,1,1+k/3,1)
    assert c[0]==1 and 3*(c[1]-c[0])==0 and 6*(c[0]-2*c[1]+c[2])==2*k
# double cover at t and t+4 follows from two copies of all 4 homogeneous arcs
print('PASS 56')
