"""Exhaustive small menu versus adaptive planning, and ordinary/exception templates."""
from Vector43 import *
from functools import lru_cache
def word(x,base,width,n):
    a=(x-base)*2**n/width
    assert 0<=a<2**n
    return a//1
def plan(P,modes,method='bits'):
    # State is a set of surviving rows and depths already paid. Prefixes can be constant.
    limits=[1 if method=='poles' else 3 for i in range(4)]
    def outcomes(i,d):
        return tuple(m[i] if method=='poles'and d else word(m[i],-2,16,d)for m in modes)
    @lru_cache(None)
    def dp(S,D):
        labs=set(P[r]for r in S)
        if len(labs)==1:return 0,next(iter(labs))
        branches=[]
        for i,d in enumerate(D):
            if d==limits[i]:continue
            V=outcomes(i,d+1)
            if len({modes[j][i]for j in S})==1:continue
            K=list(D);K[i]+=1
            children={}
            for v in sorted(set(V[r]for r in S)):
                cost,tree=dp(tuple(r for r in S if V[r]==v),tuple(K))
                children[str(v)]=[cost,tree]
            branches.append([1+max(s for s,t in children.values()),i,children])
        a,i,B=min(branches,key=lambda z:z[:2])
        return a,dict(ask=i,responses=B)
    best=dp(tuple(P),(0,)*4)
    partitions=[];local={};tally={};paths=[]
    for K in sorted(product(*(range(t+1)for t in limits)),key=lambda y:(sum(y),y)):
        U=[outcomes(i,d)for i,d in enumerate(K)]
        T={}
        for i in P:T.setdefault(tuple(u[i]for u in U),[]).append(i)
        ok=True
        for y,R in T.items():
            good=set(P[r]for r in R)
            if len(good)==1:
                for i in R:local.setdefault(i,(sum(K),K))
            else:ok=False
            label=next(iter(good))if len(good)==1 else 'mixed'
            tally[label]=tally.get(label,0)+1
            if method=='poles':
                paths.append([K,y,R,label])
        if ok:partitions.append(K)
    return dict(online=best[0],tree=best[1],states=dp.cache_info().currsize,
                fixed=sum(partitions[0]),depths=partitions[0],local=local,histories=tally,paths=paths)
def run():
    S=json.loads(Path('Vector43.json').read_bytes())
    t=read()
    Y=[tuple(map(F,s['key']))for s in S]
    assert len(Y)==len(set(Y))==36
    hard={};gap={}
    for i,z in enumerate(S):
        a,v,b=[x['state']for x in z['proof']]
        assert 'unknown'not in (a,v,b)
        hard[i]='accept'if v=='below'else 'reject'
        if a=='below':gap[i]='accept'
        if b=='over':gap[i]='reject'
    tb={}
    for label,P in [('hard',hard),('gap',gap)]:
        for method in ('poles','bits'):
            r=plan(P,Y,method)
            tb[label+method]=r
            print(label,method,len(P),'adaptive',r['online'],'fixed',r['fixed'],r['depths'],'local at upper corner',r['local'][len(S)-1],r['histories'])
    # Offline stress path only. Replace on a single source. An exception is solved
    # by a new feasible completion, not by swapping a different net per location.
    zero=Y.index((0,0,0,0));X=max(Y);T=[]
    for n in range(5):
        for I in combinations(range(4),n):
            compatible=[j for j,y in enumerate(Y)if all(y[i]==X[i]for i in I)]
            baseline=Y.index(tuple(X[i]if i in I else Y[zero][i]for i in range(4)))
            legal=[r for r in compatible if hard[r]=='accept']
            fallback=min(legal,key=lambda i:F(S[i]['proof'][1]['sq'])) if legal else None
            T.append(dict(known=I,baseline=baseline,baseline_ok=baseline in legal,completion=fallback,
                          needed_exception=baseline not in legal and fallback!=None))
    exc=[q for q in T if q['needed_exception']]
    print('exceptional sets',exc)
    tb['refill']=T
    Path('Table43.json').write_text(json.dumps(tb,indent=1,default=str),encoding='utf8')
if __name__=='__main__':run()
