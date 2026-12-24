"""Proof-producing minimax search, continuous mode boxes. The policy sees no real source."""
from Search43 import *
from math import comb
from collections import Counter
from itertools import product
import gzip
def words(i,k):
    return [bin(2**k+j)[3:]for j in range(1<<k)if valid(i,bin(2**k+j)[3:])]
@lru_cache(None)
def cells1(i,k):return words(i,k)
def cells(K):return product(*(cells1(i,k)for i,k in enumerate(K)))
def allocations(b):
    for i in range(b+1):
        for j in range(b-i+1):
            for k in range(b-i-j+1):yield (i,j,k,b-i-j-k)
def run():
    rt=('',)*4;t=time.perf_counter()
    keys={};records=[]
    def use(a,w,h):
        key=a,w,h
        if key not in keys:
            k,z=gate(a,w,h);assert k
            keys[key]=len(records);records.append((a,w,h,k,z))
        return keys[key]
    def support(s):
        L,U,_=parts(s);verdict=cap(s);assert verdict
        if verdict=='reject':return use(L,4096,9)
        return use(U,3968,11)
    def reachable(s):
        L,U,closed=parts(s);V=tuple(x-(not f)for x,f in zip(U,closed))
        if gate(L,4095,9)[0]==-1:return dict(valid=use(L,4095,9))
        if gate(V,3968,11)[0]==1:return dict(valid=use(V,3968,11))
        assert gate(L,4096,9)[0]==1 and gate(U,3968,11)[0]==-1
        return dict(conflict=[use(L,4096,9),use(U,3968,11)])
    def proof(s):
        a,b=refute(s,4032);return use(a,4032,9),use(b,4032,11)
    dec=search()
    for b in range(8,17):
        ok,tree=dec(rt,b)
        if ok:break
    assert ok
    cert={};dist=Counter()
    def put(s,T):
        if isinstance(T,str):
            idx=support(s);cert[','.join(s)]=[T,idx];dist[sum(map(len,s))]+=1
            return dict(stop=T,certificate=idx,**reachable(s))
        i=T['ask'];return dict(field=i,next={str(k):put(nxt(s,i,k),v)for k,v in T['next'].items()})
    policy=put(rt,tree)
    anti=search(True,4032,b-1);ok,tree=anti(rt,b-1);assert not ok
    DAG={}
    def lower(s,Y):
        k=','.join(s)
        if k in DAG:return
        if 'pair'in Y:
            DAG[k]=dict(pair=proof(s));return
        DAG[k]=dict(choice={str(i):v for i,v,_ in Y['all']})
        for i,v,z in Y['all']:lower(nxt(s,i,v),z)
    lower(rt,tree)
    print('adaptive',b,'leaves',len(cert),'lengths',sorted(dist.items()),'adversary DAG',len(DAG),
          'terminal',sum('pair'in q for q in DAG.values()),'distinct geometric proofs',len(records),round(time.perf_counter()-t,3),'s',flush=True)
    for d in range(b,17):
        ks=sorted((k for k in allocations(d)if max(k)<=4),key=lambda k:(max(k),sum(v*v for v in k)))
        K=next((k for k in ks if all(cap(s)for s in cells(k))),None)
        if K:break
    assert K
    fixed={','.join(s):support(s)for s in cells(K)}
    allbad={}
    for J in allocations(d-1):
        s=next(q for q in cells(J)if refute(q,4032))
        allbad[','.join(s)]=proof(s)
    assert len(allbad)==comb(d+2,3)
    print('fixed',d,K,'leaf count',len(fixed),'excluded allocations',len(allbad),'all certificates',len(records),
          'cumulative search',round(time.perf_counter()-t,3),'s',flush=True)
    out=dict(unit=M,weightUnit=4096,adaptive=b,worstLower=DAG,policy=policy,library=records,
        staticDepths=K,staticLeaves=fixed,staticFeasibility={','.join(s):reachable(s)for s in cells(K)},staticExcluded=allbad)
    Path('Continuous43.json.gz').write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0))
    Path('Policy43.json').write_text(json.dumps(policy,indent=1),encoding='utf8')
if __name__=='__main__':run()
