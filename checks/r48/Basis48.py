"""Rational version. V is listed by COLUMNS, spaces as tuples of row vectors."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import comb

def eye(d):
    return tuple(tuple(Q(i==j) for i in range(d)) for j in range(d))

def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))

@lru_cache(None)
def span(vs):
    if not vs:return ()
    z=[list(map(Q,v)) for v in vs]
    r=0
    for j in range(len(z[0])):
        k=next((i for i in range(r,len(z)) if z[i][j]),None)
        if k is None:continue
        z[r],z[k]=z[k],z[r]
        x=z[r][j]
        if x!=1:z[r]=[e/x for e in z[r]]
        for i,v in enumerate(z):
            if r!=i and v[j]:
                z[i]=[a-v[j]*b for a,b in zip(v,z[r])]
        r+=1
        if r==len(z):break
    return tuple(tuple(v) for v in z[:r])

def perp(A,d):
    a=span(A)
    piv=[next(j for j,x in enumerate(v) if x) for v in a]
    v=[]
    for i,e in enumerate(eye(d)):
        if i in piv:continue
        t=list(e)
        for j,row in zip(piv,a):t[j]=-row[i]
        v.append(tuple(t))
    return span(tuple(v))

def codec(cols):
    d=len(cols)
    assert len(span(cols))==d
    # RREF of transpose matrix, augmented by identity
    E=eye(d)
    R=span(tuple(tuple(row)+e for row,e in zip(zip(*cols),E)))
    inv=tuple(v[d:] for v in R)
    assert tuple(tuple(dot(w,v) for v in cols) for w in inv)==E
    low=tuple(sum(min(x,0) for x in w) for w in inv)
    scale=tuple(sum(map(abs,w)) for w in inv)
    return dict(cols=cols,rows=inv,base=low,scale=scale)

def encode(c,x):
    return tuple((dot(w,x)-b)/s for w,b,s in zip(c['rows'],c['base'],c['scale']))

def decode(c,u):
    t=[a+b*j for a,b,j in zip(c['base'],c['scale'],u)]
    return tuple(dot(w,t) for w in zip(*c['cols']))

def solve(d, matrices, exps, brute=True):
    # matrices have monomial-aligned derivatives as rows
    R=tuple(span(A) for A in matrices)
    K=tuple(perp(A,d) for A in R)
    def pat(v):return tuple(int(any(dot(w,v) for w in A)) for A in R)
    def perf(cols):
        vals=list(zip(*(pat(v) for v in cols)))
        cnt=tuple(map(sum,vals))
        f=sum(max((Q(i,e) for i,e in zip(pat(v),exps)),default=Q()) for v in cols)
        a=max(Q(i,e) for i,e in zip(cnt,exps))
        return dict(counts=cnt,fixed=f,adaptive=a,**codec(cols))
    # Distinct sums of derivative row spaces, then take orthogonal complements.
    sums={()}
    for A in R:sums|={span(s+A) for s in sums}
    W=sorted((perp(s,d) for s in sums if len(s)<d),key=lambda w:(len(w),w))
    masks=[tuple(map(max,zip(*(pat(v) for v in space)))) for space in W]
    # Greedy extension along the nested chain gives an exact fixed optimizer.
    chain=[];cols=()
    for e in sorted(set(exps),reverse=True):
        a=span(sum((s for s,k in zip(R,exps) if k<=e),()))
        w=perp(a,d);chain.append((e,len(a)))
        for v in w:
            if len(span(cols+(v,)))>len(cols):cols+=(v,)
    for v in eye(d):
        if len(span(cols+(v,)))>len(cols):cols+=(v,)
    fixed=perf(cols)
    assert fixed['fixed']==sum((Q(1,e)-(Q(1,chain[j-1][0]) if j else 0))*k
                                  for j,(e,k) in enumerate(chain))
    stats={'dfs':0,'rank_cut':0,'budget_cut':0,'hall_calls':0}
    @lru_cache(None)
    def hall(cnt,taken=()):
        # Rado in the quotient by previously chosen columns. Collapse equal sums.
        stats['hall_calls']+=1
        if sum(cnt)+len(taken)>d:return False
        tab={taken:0}
        for n,w in zip(cnt,W):
            if not n:continue
            for s,count in list(tab.items()):
                z=span(s+w)
                if len(z)<len(taken)+count+n:return False
                tab[z]=max(tab.get(z,0),count+n)
        return True
    def feasible(t):
        cap=tuple(int(t*e) for e in exps)
        if any(c<len(a) for c,a in zip(cap,R)):return None
        # Costs are numbers of columns outside each kernel.
        suffix=[sum(len(w) for w in W[j:]) for j in range(len(W)+1)]
        def dfs(count,rest,cap):
            stats['dfs']+=1
            j=len(count)
            if rest==0:return count+(0,)*(len(W)-j)
            if j==len(W) or rest>suffix[j]:return None
            if sum(cap)<rest*min(map(sum,masks[j:])) or any(
                c<rest and all(m[i] for m in masks[j:]) for i,c in enumerate(cap)):
                stats['budget_cut']+=1;return None
            up=min([rest,len(W[j])]+[c for c,w in zip(cap,masks[j]) if w])
            for n in range(up,-1,-1):
                if n and not hall(count+(n,)):
                    stats['rank_cut']+=1;continue
                z=dfs(count+(n,),rest-n,tuple(c-n*w for c,w in zip(cap,masks[j])))
                if z is not None:return z
        return dfs((),d,cap)
    cand=sorted({Q(i,e) for e in exps for i in range(1,d+1)})
    bad,good=-1,len(cand)-1
    while good>bad+1:
        mid=(bad+good)//2
        if feasible(cand[mid]) is None:bad=mid
        else:good=mid
    cnt=feasible(cand[good])
    assert cnt is not None and hall(cnt)
    # Recover a matrix without enumerating all bases.
    taken=();rem=list(cnt)
    for j,n in enumerate(cnt):
        for _ in range(n):
            rem[j]-=1
            for v in W[j]:
                h=span(taken+(v,))
                if len(h)==len(taken)+1 and hall(tuple(rem),h):
                    taken+=(v,);break
            else:raise AssertionError('no transversal')
    adapt=perf(taken)
    assert adapt['adaptive']==cand[good]
    pool=sorted(set(sum(W,())))
    misc=dict(spaces=len(W),vectors=len(pool),subsets=comb(len(pool),d),
              hall_cache_hits=hall.cache_info().hits,**stats)
    if brute:
        vals=[perf(b) for b in combinations(pool,d) if len(span(b))==d]
        assert min(v['fixed'] for v in vals)==fixed['fixed']
        assert min(v['adaptive'] for v in vals)==adapt['adaptive']
        misc['bases']=len(vals)
        misc['total_min']=min(sum(v['counts']) for v in vals)
    return dict(natural=perf(eye(d)),fixed=fixed,adaptive=adapt,chain=chain,
        kernels=K,counts=cnt,masks=masks,spaces=W,metrics=misc)

def stress(n=10):
    d=2*n;E=eye(d)
    R=[E[:n],E[n:],tuple(tuple(x-y for x,y in zip(u,v)) for u,v in zip(E[:n],E[n:]))]
    z=solve(d,R,[1,1,1],False)
    assert z['adaptive']['adaptive']==(4*n+2)//3
    return dict(n=n,counts=z['adaptive']['counts'],independent=3**n,
                cols=z['adaptive']['cols'],metrics=z['metrics'])
