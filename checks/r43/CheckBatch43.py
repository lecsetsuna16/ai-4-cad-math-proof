"""Verify a 3-round upper strategy and defeat all 2-round strategies with budget eleven."""
import CheckContinuous43 as c
from collections import Counter
from itertools import product
from math import comb
from pathlib import Path
import json,gzip
if not __debug__:raise RuntimeError
def run():
    D=json.loads(gzip.decompress(Path('Batch43.json.gz').read_bytes()))
    c.P=D['library'];nr=sum(c.verify(q)for q in c.P)
    T=Counter()
    def visit(s,d,rnd):
        n=sum(map(len,s));assert rnd<=3 and n<=11
        if 'buy' in d:
            J=d['buy'];assert len(J)==4 and min(J)>=0 and sum(J)>0
            def options(i,p,m):
                for x in product('01',repeat=m):
                    z=p+''.join(x)
                    if c.possible(i,z):yield z
            assert set(d['reply'])=={','.join(v) for v in product(*(options(i,x,j) for i,(x,j)in enumerate(zip(s,J))))}
            for w,t in d['reply'].items():visit(tuple(w.split(',')),t,rnd+1)
        elif 'conflict'in d:
            assert not c.existence(d,s,'empty')
            T['empty']+=1
        else:
            label='accept'if 'accept'in d else 'reject'
            assert label==c.terminal(s,d[label]) and c.existence(d,s,label)
            T[rnd,n]+=1
    visit(('',)*4,D['policy'],0)
    for k,z in D['pairs'].items():
        s=k.split(',');assert len(s)==4 and sum(map(len,s))==11
        c.pair(s,z)
    heads=set();count=0
    for p,keys in D['excluded'].items():
        s=p.split(',');assert len(s)==4
        J=tuple(map(len,s));r=11-sum(J);assert r>=0
        heads.add(J);tails=set()
        for k in keys:
            assert k in D['pairs'];f=k.split(',')
            assert all(y.startswith(x)for x,y in zip(s,f))
            tails.add(tuple(len(y)-len(x)for x,y in zip(s,f)))
        assert len(tails)==comb(r+3,3)
        count+=len(tails)
    print('batch leaves',T)
    print('first plans',len(heads),'two-stage exclusions',count,'distinct pairs',len(D['pairs']),'proofs',len(c.P),'coefficient checks',nr)
    assert len(heads)==comb(15,4)and count==comb(18,7)and not D['failed']
if __name__=='__main__':run()
