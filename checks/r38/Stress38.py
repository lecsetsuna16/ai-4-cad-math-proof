"""Non-geometric synthetic regression of the algorithms, deterministic seed.
Exact principal checks remain independent of these finite stress cases."""
import random
from Search38 import *
from Price38 import Pricer
from Demand38 import sparse
from functools import lru_cache
def tiny(m):
    # Explicit enumeration of the next legal question, total cost of the
    # resulting leaf computed directly, including prefix replacement.
    @lru_cache(None)
    def best(worlds,tests):
        if len({m.labels[i]for i in worlds})==1:
            return sum(a.cost for a in m.actions if a.name in tests and (a.name!='X1'or 'X2'not in tests))
        vals=[]
        for a in m.actions:
            if a.name in tests:continue
            parts={}
            for i in worlds:parts.setdefault(a.responses[i],set()).add(i)
            if len(parts)<2:continue
            ok=[best(frozenset(x),tests|{a.name})for x in parts.values()]
            if None not in ok:vals.append(max(ok))
        return min(vals,default=None)
    return best(frozenset(range(len(m.worlds))),frozenset())
def main():
    g=random.Random(80371);stats=Counter()
    for k in range(180):
        n=g.randint(3,10);m=g.randint(2,5)
        h=g.randint(2,5)
        rows=[]
        for j in range(n):
            d=g.randrange(4)
            rows.append((d//2,d,*(g.randrange(2)for i in range(m-2))))
        labels=[0,1]+[g.randrange(2)for i in range(n-2)]
        t=select_actions(['X1','X2']+['t'+str(i)for i in range(m-2)],[1,h]+[g.randint(1,4)for i in range(m-2)],list(range(n)),lambda i:labels[i],lambda i:rows[i])
        v=tiny(t)
        stats['full'if v!=None else'impossible']+=1
        assert Pricer(t).solve().get('value')==v
        for b in ([v-1,v]if v!=None else [sum(a.cost for a in t.actions)]):
            ok=v!=None and b>=v
            a=Atlas(t,b)
            r=a.prune()[0];u=a.prune(mode='route')[0]
            assert not ok or r and u
            assert not u or r
            assert (sparse(t,b)['status']!='NO')==bool(r)
            if r and not u:stats['route_strict']+=1
            for mode in ['ac','raw']:
                x=Master(t,b,mode,limit=5000).run()
                assert x['status']==('YES'if ok else'NO')
            assert (Guided(t,b,'ac').run()['status']=='YES')==ok
            stats['budgets']+=1
    print(stats);save('Stress38.json',dict(stats))
if __name__=='__main__':main()
