"""Independent checking of the Pareto certificate (at most three different coefficient sites)."""
from pathlib import Path
from math import comb
import json,gzip
import CheckContinuous43 as c
from itertools import combinations
if not __debug__:raise RuntimeError
def run():
    t=json.loads(gzip.decompress(Path('Trade43.json.gz').read_bytes()))
    c.P=t['library'];r=sum(c.verify(a)for a in c.P)
    def pair(ids):
        a,b=(c.P[j]for j in ids)
        assert a[1]==b[1]and a[1] in (3968,4032,4095)
        assert a[2:4]==[9,-1] and b[2:4]==[11,1]
        return a[0],b[0]
    def walk(n,s,B=None):
        if 'ask' not in n:
            if 'conflict'in n:
                assert not c.existence(n,s,'empty');return [(0,0,0)]
            lab='accept'if'accept'in n else'reject'
            assert c.terminal(s,n[lab])==lab and c.existence(n,s,lab)
            return [(sum(map(len,s)),sum(bool(x)for x in s),1)]
        i=n['ask'];assert 0<=i<4 and sum(bool(x)for x in s)<=3
        if B:assert len(s[i])<B[i]
        assert set(n['children'])=={j for j in '01'if c.possible(i,s[i]+j)}
        return sum((walk(z,s[:i]+(s[i]+v,)+s[i+1:],B) for v,z in n['children'].items()),[])
    root=('',)*4;K=t['static']
    for k,B in [('policy',None),('fixedPlan',K)]:
        R=walk(t[k],root,B);print(k,'leaves',len(R),'honest',sum(z for x,y,z in R),'max',max(R))
        assert max(y for x,y,z in R)==3
        if B is None:assert max(R)[0]==14
    G=t['worstLower'];assert ',,,'in G
    for k,x in G.items():
        s=k.split(',');c.lohi(s)
        assert len(s)==4 and s.count('')>=1 and sum(map(len,s))<=13
        if 'pair'in x:
            assert sum(map(len,s))==13
            c.pair(s,x['pair'])
        else:
            assert set(x['choice'])=={str(i)for i in range(4)if s[i]or s.count('')>=2}
            for i,y in x['choice'].items():
                S=s[:];S[int(i)]+=str(y);assert ','.join(S)in G
    assert len(t['polePairs'])==6
    assert set(tuple(p)for p,d in t['polePairs'])==set(combinations(range(4),2))
    for p,d in t['polePairs']:
        a,b=pair(d);assert all(a[i]==b[i]for i in p)and b==[22*c.M//5]*4
    n=sum(K)-1;seen=set()
    for key,u in t['staticLower'].items():
        q=tuple(map(int,key.split(',')));seen.add(q)
        assert len(q)==4 and min(q)==0 and sum(q)==n
        a,b=pair(u)
        for x,y,k in zip(a,b,q):assert (x+2*c.M)*2**k//(16*c.M)==(y+2*c.M)*2**k//(16*c.M)
    print(len(G),'nodes',len(c.P),'certificates',r,'direct tests',len(seen),'static exclusions')
    total=comb(n+3,3)-comb(n-1,3)
    assert total==len(seen)+len(t['unresolved'])
    print('uncovered static depth allocations',len(t['unresolved']))
if __name__=='__main__':run()
