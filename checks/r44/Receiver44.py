"""Exact receiver for the near-hole prefix history only. Does not read example nets."""
import json,sys
from fractions import Fraction as F
from functools import lru_cache
from Atlas44 import H,rad,slack,primitive
def interval(i,k,p):
    l,h=(F(1,4),F(1,4)+F(1,2**p))if i<2 else(F(7,8),F(113,128))
    x=l+(h-l)*F(int(k or '0',2),2**len(k));return x,x+(h-l)/2**len(k)
def answer(p,s,g=F(1,2048)):
    assert p in (11,12)
    U=[interval(i,k,p)for i,k in enumerate(s)]
    L=primitive([U[0][0],U[1][0],1-U[2][0],1])
    R=primitive([U[0][1],U[1][1],1-U[2][1],1])
    # The entire initial corner box satisfies both strict old report constraints.
    assert all(slack(z,h)>0 for z in [L,R]for h,_ in H)
    good=rad(L,-g.numerator,g.denominator)<=0
    bad=rad(R,g.numerator,g.denominator)>0
    return ('mixed'if bad else 'accept')if good else ('reject'if bad else 'promise_empty')
def step(s,i,k):return (*s[:i],s[i]+k,*s[i+1:])
@lru_cache(None)
def search(p,s,n):
    name=answer(p,s)
    if name!='mixed':return {'stop':name}
    if not n:return None
    for i in range(3):
        a=search(p,step(s,i,'0'),n-1)
        if a is None:continue
        b=search(p,step(s,i,'1'),n-1)
        if b is not None:return dict(field=i,left=a,right=b)
def solve(p):
    for n in range(5):
        tr=search(p,('','',''),n)
        if tr is not None:return n,tr
    raise ValueError
def play(p,r):
    n,t=solve(p)
    depth=[p,p,7];s=['','','']
    for v in r:
        if v not in '01' or 'stop'in t:return dict(error='nonbinary or excess')
        i=t['field'];depth[i]+=1;s[i]+=v;t=t['right' if v=='1'else 'left']
    return dict(worstAdditionalBits=n,history=s,paidDepths=depth,
        next=t.get('stop')if 'stop'in t else [("W20","W02","Z00um")[t['field']],depth[t['field']]+1])
if __name__=='__main__':
    if len(sys.argv)>1:print(json.dumps(play(int(sys.argv[1]),sys.argv[2]if len(sys.argv)>2 else '')))
    else:
        from pathlib import Path
        T={p:solve(p)for p in (11,12)}
        print(T)
        Path('Receiver44.json').write_text(json.dumps(T,indent=1))
