"""Exact, stand-alone validation. Python 3.11+, stdlib, no solver calls.
Rows are zero indexed by half and then lexicographic (i,j).
"""
from pathlib import Path
import json
from math import comb
from fractions import Fraction as Q
from functools import lru_cache
if not __debug__:raise RuntimeError('Assertions required')
d=json.loads(Path(__file__).with_name('Proof72.json').read_text())
def c(n,k):return comb(n,k) if 0<=k<=n else 0
# Reconstruct D by expansion on the triangle t=1-x-y, independent of proposer.
pq=[(a,b) for a in range(8) for b in range(6)]
T=[]
for i in range(13):
    for j in range(13-i):
        divisor=comb(12,i)*comb(12-i,j)
        row=tuple(Q(c(7,a)*c(5,b)*c(7-a,j-b)*c(5-b,i-a),divisor) for a,b in pq)
        assert sum(row)==1
        T.append(row)
T=T+[r[::-1] for r in T]
uniq={r:T.index(r) for r in T}
allrows=set(uniq.values())
assert len(T)==182 and len(allrows)==169
C=Q(706459986831561469,25347970570230000)
assert Q(d["old_opt"])==C
dual=list(map(Q,d['dual']))
assert len(dual)==48 and max(map(abs,dual))==C
assert max(abs(sum(a*b for a,b in zip(u,dual))) for u in T)==1
# Upper witness: directly multiply L D, including all off-diagonal terms.
S=d['selection']
assert len(S)==len(set(S))==72 and set(S)<=allrows
assert len(d['decoder'])==48
norms=[]
for j,raw in enumerate(d['decoder']):
    assert len(set(t for t,b in raw))==len(raw)
    l=[(t,Q(b)) for t,b in raw]
    assert all(t in S for t,b in l)
    e=[sum(b*T[t][k] for t,b in l) for k in range(48)]
    assert e==[int(k==j) for k in range(48)]
    norms.append(sum(abs(b) for t,b in l))
assert max(norms)==C
print('Full-table dual witness and all 48 x 48 products PASS')
print('72 rows, norm',C,'=',float(C),'worst output rows',[i for i,c0 in enumerate(norms) if c0==C])
# For a full integer vector v and output coordinate k, any acceptable table must have
# at least one row with C*|D_i v| >= v_k. Recompute each such set from scratch.
K={r:tuple(int(a*792) for a in T[r]) for r in allrows}
assert all(all(Q(z,792)==a for z,a in zip(k,T[r])) for r,k in K.items())
def must(k,v):
    assert len(v)==48 and all(isinstance(a,int) for a in v) and v[k]>0
    return frozenset(i for i in allrows if
        abs(sum(a*b for a,b in zip(K[i],v)))*C.numerator >= 792*v[k]*C.denominator)
forced=set()
for i,k,v in d['forced']:
    assert must(k,v)=={i}
    forced.add(i)
assert len(forced)==60 and forced<=set(S)
groups=set()
for stated,k,v in d['groups']:
    g=must(k,v)
    assert g and not g&forced and g<=set(stated)
    assert not set(stated)&forced and set(stated)<=allrows
    groups.add(g)
assert all(set(S)&r for r in groups)
# Exhaustive minimum transversal on the family of necessary sets.
# Select a group. Every feasible solution contains at least one of its elements;
# selecting that element removes all groups it hits. No numerical tolerances.
@lru_cache(None)
def hit(G):
    if not G:return 0
    group=min(G,key=lambda z:(len(z),sorted(z)))
    return 1+min(hit(frozenset(h for h in G if i not in h)) for i in group)
extra=hit(frozenset(groups))
print('forced',len(forced),'extra groups',len(groups),'minimum additional hits',extra,'states',hit.cache_info().currsize)
assert len(forced)+extra==len(S)
print('minimum 72 rows PASS',S)
