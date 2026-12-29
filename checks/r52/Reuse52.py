"""Reuse certificates on exactly the same UV cells. Prices count coefficient payload only."""
from fractions import Fraction as F
from math import lcm
from functools import lru_cache
from collections import Counter
from Codec52 import do,nets
from Cover52 import children,rays,Block,root
def reuse(g,tree,mode,n,T=0,skew=False):
    caps=[];t=do(mode,n,T,skew,True,caps);data=nets(skew)+caps
    mats=[root(dict(deg=[7,5],H=v)) for v in data]
    scales=[lcm(*(z.denominator for h in v for z in h)) for v in data]
    @lru_cache(None)
    def kids(i,s):return children(net(i,s))
    @lru_cache(None)
    def net(i,s):return mats[i] if not s else kids(i,s[:-1])[int(s[-1])]
    @lru_cache(None)
    def err(i,s):
        D=scales[i];B=scales[i+2]
        # Common dyadic scale cancels. Qtilde-Q, dehomogenized with bound |S| <= 3.
        p=0;q=None
        for row,col in zip(net(i,s),net(i+2,s)):
            for u,v in zip(row,col):
                h=[abs(l*B-m*D) for l,m in zip(u,v)]
                p=max(p,2*max(h[:3])+3*h[-1])
                q=v[3]*D if q is None else min(q,v[3]*D)
        assert q>0
        return F(p,q)
    @lru_cache(None)
    def proj(i,s,k):
        H=net(i,s)
        l,r=Block(H,s,i%2==0,F(1,2),F(7,8)).span(k)
        return F(*l),F(*r)
    delta=tree['delta']
    def proof(i,s,t,k,sg,tau):
        a,b=proj(i,s,k);c,d=proj(i+1,t,k)
        v=c-b if sg else a-d
        return v>0 and v*v>tau*tau*sum(x*x for x in rays[k])
    counts=Counter();first={};stream=iter(tree['tree'])
    def go(s,t):
        c=next(stream)
        if c=='.':
            for j in '0123':go(s+j,t) if len(s)==len(t) else go(s,t+j)
        elif c not in 'xy':
            k,j=divmod(ord(c)-65,2)
            assert proof(0,s,t,k,j,delta)
            z=err(0,s)+err(1,t)
            if proof(0,s,t,k,j,delta+z):rank='local_budget'
            elif proof(2,s,t,k,j,delta):rank='old_direction'
            elif any(proof(2,s,t,k2,j2,delta) for k2 in range(25) for j2 in [0,1]):rank='new_direction'
            else:rank='unproved'
            counts[rank]+=1;first.setdefault(rank,[s,t])
    go('','')
    assert next(stream,None)==None and sum(counts.values())==sum(tree['leaves'].get(k,0) for k in ['axis','tilt'])
    margin=t['actual_bound'].get('E')
    out=dict(mode=mode,n=n,T=T,skew=skew,counts=dict(counts),first=first,actual_global=margin,
        root_transfer=margin is not None and (delta+2*margin)**2<tree['certified2'])
    kids.cache_clear();net.cache_clear();err.cache_clear();proj.cache_clear()
    return out
def examples(g,t):
    result=[]
    for mode,n,T,sk in [('source',16,0,False),('half',16,0,False),('both',16,0,False),('both',16,0,True),('source',24,2**22,False)]:
        r=reuse(g,t,mode,n,T,sk);result.append(r)
        print(mode,n,T,sk,r['root_transfer'],r['counts'],flush=True)
    return result
if __name__=='__main__':
    from Shell52 import build
    from Cover52 import solve
    z=build();t=solve(z,F(9,100),8,25)
    examples(z,t)
