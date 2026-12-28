from CheckAtlas44 import *
from functools import lru_cache
def check():
    B=read('Grid');A=menu(32)
    P=[A[k]for k in B['chosen']];assert len(P)==8 and P==[tuple(map(F,t))for t in B['Q']]
    E=vertices(P,True)
    assert E and all(not positive(z,F(1,100))for z in E)
    W=[]
    for u in B['lower']:
        z=vec(u)
        assert all(at(z,h)<=0 for h in H) and all(at(z,H[i])<0 for i in [1,3,4,6,7])
        assert positive(z,F(1,100))
        W.append(z)
    # For each location use the actual 5-bit integer point. Only strict cuts count.
    cols=[]
    for q in A:
        h=basis(*q);m=sum(1<<k for k,v in enumerate(W)if at(v,h)>0)
        if m:cols.append(m)
    V=sorted(set(cols),key=lambda x:-x.bit_count())
    V=[x for x in V if not any(x!=y and (x&y)==x for y in V)]
    rows=[sum(1<<j for j,v in enumerate(V)if v>>i&1)for i in range(len(W))]
    order=sorted(range(len(rows)),key=lambda k:rows[k].bit_count())
    @cache
    def lost(S,n):
        if not S:return False
        if n==0:return True
        block=0;cnt=0;i=None
        for j in order:
            if S>>j&1 and not block&rows[j]:
                if i is None:i=j
                block|=rows[j];cnt+=1
                if cnt>n:return True
        candidates={S&V[k]for k in elements(rows[i])}
        return all(lost(S^x,n-1)for x in candidates if not any(x!=y and x&y==x for y in candidates))
    assert lost((1<<len(W))-1,7)
    print('PASS at depth 5: min 8, candidates',len(A),'sources',len(W),'maximal columns',len(V),'states',lost.cache_info().currsize)
if __name__=='__main__':check()
