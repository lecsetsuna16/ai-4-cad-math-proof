"""Independent rank obstruction by enumeration of bases in two exposed faces."""
from Rank58 import *
import itertools
def exposed():
    d=json.loads((root/'star33.json').read_bytes())
    h,D=design(3,3);n=16;x=list(map(Q,d['dual']));C=Q(d['old_opt'])
    def possible(v):
        j=next(j for j,a in enumerate(v) if abs(a)==C)
        assert max(abs(dot(a,v)) for a in D.values())==h
        A=[i for i,a in D.items() if abs(dot(a,v))==h]
        results=set()
        for ids in itertools.combinations(A,n):
            # pivoted rational solve D_ids^t z = h e_j. Reject singular completions.
            B=[[Q(D[y][i]) for y in ids]+[Q((i==j)*h)] for i in range(n)]
            for k in range(n):
                l=next((t for t in range(k,n) if B[t][k]),None)
                if l is None:break
                B[k],B[l]=B[l],B[k];B[k]=[x/B[k][k] for x in B[k]]
                for t in range(n):
                    if t!=k and B[t][k]:B[t]=[x-B[t][k]*y for x,y in zip(B[t],B[k])]
            else:
                if sum(abs(b[-1]) for b in B)==C:results.add(frozenset(i for i,b in zip(ids,B) if b[-1]))
        assert results
        print('target',j,'sat',len(A),'supports',len(results),'common',len(set.intersection(*map(set,results))))
        return results
    a,b=possible(x),possible(x[::-1])
    ids=[t|s for t in a for s in b]
    print('two-output union cardinalities',list(map(len,ids)))
    assert min(map(len,ids))==20
    # One strict witness per short union, post-verified. No global hitting recursion.
    for S in ids:
        if len(S)==20:
            bad=next((k for _,k,v in d['forced']+d['groups'] if v[k]*h>C*max(abs(dot(D[j],v)) for j in S)),None)
            assert bad is not None
            print('blocked 20 by coordinate',bad)
if __name__=='__main__':exposed()
