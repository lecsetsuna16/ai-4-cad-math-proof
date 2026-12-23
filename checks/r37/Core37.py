"""Prune true physical rows into small lower bounds for a sequential strategy.
Uses physical witnesses only. No imports from selection or dynamic table code."""
from CheckShell37 import rows,Q,Path,read,json
from functools import lru_cache
def game(W):
    d=read('Shell37.json')
    price={n+str(i+1):v for n in 'JM'for i,v in enumerate(d[n])}
    price.update(R=d['ref'],F=d['fallback'],C3=d['centerJ'],C4=d['centerJ'])
    for i,n in enumerate('XY'):
        for j,c in enumerate(d['prefix'][i]):price[n+str(j+1)]=c
    H=sum(1<<i for i,w in enumerate(W) if w['label']=='reject')
    P={}
    for a in price:
        Z=P[a]={}
        for i,w in enumerate(W):
            z=w['out'][a];Z[z]=Z.get(z,0)|(1<<i)
    @lru_cache(100000)
    def can(S,B,cache):
        if not S&H or not S&~H:return True
        if B<=0:return False
        for a,c in price.items():
            # Only positive-price moves that change the answer partition.
            # Constant prefix credit can instead be purchased with the suffix.
            if a in ('X2','Y2') and a[0] in cache:c-=price[a[0]+'1']
            if c>B:continue
            T=[s&S for s in P[a].values() if s&S]
            if len(T)<2:continue
            u=cache|{a[0]} if a in ('X1','Y1') else cache
            if all(can(s,B-c,u)for s in T):return True
        return False
    return lambda S,b:can(S,b,frozenset())
def shrink(W,b):
    succeeds=game(W);S=(1<<len(W))-1
    assert not succeeds(S,b)
    # Binary deletion pass, then inclusion-minimal subset in public order.
    width=1<<(len(W).bit_length()-1)
    while width:
        for i in range(0,len(W),width):
            T=S&~(((1<<width)-1)<<i)
            if T!=S and not succeeds(T,b):S=T
        width//=2
    C=[w for i,w in enumerate(W) if (S>>i)&1]
    wins=game(C);full=(1<<len(C))-1
    assert not wins(full,b) and wins(full,b+1)
    assert all(wins(full^(1<<i),b)for i in range(len(C)))
    return C
def main():
    out={}
    for name,D,b in [('small',Q('0.41'),4),('band',None,5),('right',Q('.4100000001'),7)]:
        C=shrink(list(rows(D)),b)
        print('PASS irreducible serial obstruction',name,len(C),'bound',b+1)
        out[name]=dict(excluded_budget=b,physical_rows=C)
    Path('Cores37.json').write_text(json.dumps(out,default=str,indent=1),encoding='utf8')
if __name__=='__main__':main()
