"""Independent encoding, reconstruction, new continuous witnesses. Costs are pairs."""
from Search43 import M,low,high,gate,valid,bounds
from itertools import combinations,product
from functools import lru_cache
from pathlib import Path
from fractions import Fraction as F
import gzip,json,math
def read(name):return json.loads(Path(name).read_bytes())
def enc(A,k):return tuple((a+2*M)*2**j//(16*M) for a,j in zip(A,k))
def length(g,b):
    return tuple(11-(x^y).bit_length()for x,y in zip(enc(g,[11]*4),enc(b,[11]*4)))
def le(q,r):return all(a<=b for a,b in zip(q,r))
plans=[t+(11-sum(t),) for t in product(range(12),repeat=3) if sum(t)<=11]
def mask(r):return sum(1<<k for k,d in enumerate(plans) if le(d,r))
def maximal(R):
    keep={}
    for v in sorted(R,key=lambda x:-x.bit_count()):
        if v and all(v&u!=v for u in keep):keep[v]=R[v]
    return keep
def pack(rows):
    # A set of plans that need distinct sources on one side.
    R=sorted(set(rows.values()),key=lambda u:u.bit_count())
    m=0;S=[]
    for v in R:
        if not m&v:
            m|=v;S.append(next(i for i in rows if rows[i]==v))
    return S
def cover(P):
    # Greedy first, then iterative decision under restricted uncovered sets.
    V=tuple(sorted(maximal(P),key=lambda x:-x.bit_count()))
    cols=[[x for x in V if x>>i&1]for i in range(len(plans))]
    @lru_cache(None)
    def search(U,b):
        if not U:return ()
        if not b:return
        needs=[];un=U
        while un:
            p=(un&-un).bit_length()-1;un-=1<<p
            needs.append(p)
        needs.sort(key=lambda p:len(cols[p]))
        f=0;lb=0
        for i in needs:
            if not f>>i&1:
                lb+=1
                for x in cols[i]:f|=x
                if lb>b:return
        for x in sorted(cols[needs[0]],key=lambda x:-(x&U).bit_count()):
            r=search(U&~x,b-1)
            if r is not None:return (x,)+r
    u=2**len(plans)-1;g=[];a=u
    while a:
        v=max(V,key=lambda x:(x&a).bit_count());a&=~v;g.append(v)
    print('maximal',len(V),'greedy',len(g),flush=True)
    if len(V)<200:
        for n in range(len(g)-1,0,-1):
            r=search(u,n)
            if not r:break
            g=r
    return [P[x] for x in g]
def old():
    C=read("R44-Cover-46.json");V=json.loads(gzip.decompress(Path("Continuous43.json.gz").read_bytes()))
    G,B=[[i for i,v in enumerate(V['library'])if v[1:4]==[4032,h,d]]for h,d in [(9,-1),(11,1)]]
    A={i:tuple(V['library'][i][0])for i in G+B};W={i:enc(a,(11,)*4)for i,a in A.items()}
    R={};sides=[{},{}];pairs=C['pairs'];T=C['allocations']
    for i in G:
        for j in B:
            k=tuple(11-(x^y).bit_length()for x,y in zip(W[i],W[j]))
            if sum(k)>=11:R.setdefault(k,(A[i],A[j]))
    assert all(any(enc(A[i],p)==enc(A[j],p) for i,j in pairs)for p in plans)
    joins={tuple(map(max,x,y))for x,y in combinations(T,2)}
    for p in joins:assert not any(le(p,k)for k in R)
    for p in plans:
        g,b=({enc(A[j],p)for j in I}for I in (G,B))
        for d,I,J in [(0,G,b),(1,B,g)]:
            sides[d][p]=sum(1<<j for j in I if enc(A[j],p)in J)
    lower=[pack(s) for s in sides]
    oldR={mask(k):v for k,v in R.items()};counts=[len(G),len(B),len(R),len(oldR),len(maximal(oldR)),len(joins),*(len(set(t))for t in zip(*pairs))]
    print('old',counts,'single nets lower',list(map(len,lower)),flush=True)
    return dict(counts=counts,disjoint=lower),oldR,joins
@lru_cache(None)
def candidates(i,k):
    if k==11:
        # True equality, works for every depth.
        f=set([high[i],low[i]]+[j*M//2 for j in range(-4,13) if low[i]<=j*M//2<=high[i]])
        return [(a,a) for a in sorted(f,key=lambda r:abs(r-4*M))]
    out=[]
    for h in range(2**k):
        w=bin(2**k+h)[3:]
        if valid(i,w):
            x,y,cl=bounds(i,w);out.append((x,y-(not cl)))
    return sorted(out,key=lambda t:t[0]-t[1])
def discover():
    stats,R,joins=old()
    tests=read('R44-Cover-46.json')['allocations']
    used=set();new={}
    for d in sorted(product((0,1,2,3,4,11),repeat=4),key=lambda x:(-sum(x),x)):
        if sum(d)<11 or sum([6.4 if n==0 else min(6.4,16/2**n) if n<11 else 0 for n in d])<4:continue
        if any(le(d,r) for r in used):continue
        for cells in product(*(candidates(i,n) for i,n in enumerate(d))):
            g,b=zip(*cells)
            if gate(b,4032,11)[0]!=1 or gate(g,4032,9)[0]!=-1:continue
            k=length(g,b);used.add(k);new[k]=g,b;break
    for k,p in new.items():R[mask(k)]=p
    print('new',len(new),sum(any(le(q,k)for k in new)for q in joins),'joins broken',flush=True)
    def certificate(a,h):
        s,p=gate(a,4032,h);assert s==(-1 if h==9 else 1)
        return [a,4032,h,s,p]
    selected=cover(R)
    ex=max(new,key=lambda k:sum(le(q,k)for q in tests))
    print('outside example',ex,new[ex],sum(le(q,ex)for q in tests))
    nums={j for row in selected for j in row};print('all-source upper',len(selected),len(nums))
    stats.update(new=len(new),pairs=[[certificate(g,9),certificate(b,11)]for g,b in selected],
                 outside=[certificate(new[ex][0],9),certificate(new[ex][1],11)])
    Path('Pairs44.json').write_text(json.dumps(stats,separators=(',',':')),encoding='utf8')
if __name__=='__main__':discover()
