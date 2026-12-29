"""Exact, solver independent audit. Rebuild rows by counting polarized arguments.
Input certificates supply rational left inverses and separation witnesses only.
"""
import json,math,sys
from math import comb,lcm
from fractions import Fraction as Q
from pathlib import Path
from functools import lru_cache
root=Path(__file__).resolve().parent
def choose(n,k):return comb(n,k) if 0<=k<=n else 0
def design(p,q):
    n=p+q;h=comb(n,p)
    rows=[];places={}
    for s in (0,1):
        for i in range(n+1):
            for j in range(n+1-i):
                r=tuple(choose(i,a)*choose(j,b)*choose(n-i-j,p-a-j+b)
                        for a in range(p+1) for b in range(q+1))
                k=(i,j)
                if s:r=r[::-1];k=(n-i,n-j)
                assert sum(r)==h and min(r)>=0
                assert all(sum(x*(a//(q+1) if l==0 else a%(q+1)) for a,x in enumerate(r))*n==k[l]*m*h for l,m in enumerate((p,q)))
                if k in places:assert r==rows[places[k]]
                else:places[k]=len(rows)
                rows.append(r)
    assert len(set(rows))==len(places)==(n+1)**2
    return h,{i:rows[i] for i in places.values()}
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def integers(v):
    m=lcm(*(x.denominator for x in v))
    return [x.numerator*(m//x.denominator) for x in v],m
def reduce_groups(G):
    gs=sorted(set(map(frozenset,G)),key=lambda x:(len(x),sorted(x)))
    out=[]
    for a in gs:
        if not any(b<=a for b in out):out.append(a)
    return out
def hit(G):
    """Inclusion/exclusion by most frequent column after removing dominated columns."""
    r=reduce_groups(G);mask={}
    for j,g in enumerate(r):
        assert g
        for i in g:mask[i]=mask.get(i,0)|(1<<j)
    @lru_cache(None)
    def dfs(z,ids):
        if not z:return ()
        cover=0;A=[]
        for i in sorted(ids,key=lambda i:-(mask[i]&z).bit_count()):
            v=mask[i]&z
            if not v or any(not(v&~mask[j]) for j in A):continue
            A.append(i);cover|=v
        if cover!=z:return None
        i,*rest=A
        a=dfs(z&~mask[i],tuple(rest))
        assert a!=None
        a=(i,)+a
        b=dfs(z,tuple(rest))
        return a if b is None or len(a)<=len(b) else b
    S=dfs((1<<len(r))-1,tuple(sorted(mask)))
    return S,dfs.cache_info().currsize
def audit(p,q,d):
    h,D=design(p,q);n=(p+1)*(q+1);C=Q(d['old_opt']);x,y=C.numerator,C.denominator
    S=d['selection'];norms=[]
    assert len(set(S))==len(S) and set(S)<=D.keys() and len(d['decoder'])==n
    for j,b in enumerate(d['decoder']):
        I=[i for i,w in b];assert set(I)<=set(S) and len(I)==len(set(I))
        R,m=integers([Q(w) for i,w in b])
        out=[0]*n
        for i,w in zip(I,R):
            for k,a in enumerate(D[i]):
                if a:out[k]+=w*a
        assert out==[m*h*(i==j) for i in range(n)]
        norms.append(Q(sum(map(abs,R)),m))
    V,m=integers(list(map(Q,d['dual'])))
    assert len(V)==n and max(abs(dot(v,V)) for v in D.values())==h*m and max(map(abs,V))*y==m*x
    assert max(norms)==C
    G=[]
    for named,k,v in d['forced']+d['groups']:
        assert len(v)==n and all(type(a)==int for a in v) and v[k]>0
        A={i for i,a in D.items() if x*abs(dot(a,v))>=h*y*v[k]}
        assert A and A<=(set(named) if type(named)==list else {named}) and A&set(S)
        G.append(A)
    forced={next(iter(g)) for g in G if len(g)==1}
    extra={frozenset(g) for g in G if not g&forced}
    additional,calls=hit(extra)
    assert all(set(additional)&g for g in extra)
    lb=max(n,len(forced)+len(additional))
    if (p,q)==(7,5):
        assert (len(forced),len(extra),len(additional))==(60,34,12)
        assert C==Q(706459986831561469,25347970570230000)
    print(p,q,'rank',n,'unique',len(D),'C',C,'forced',len(forced),'groups',len(extra),'extra',len(additional),'states',calls,'bounds',lb,len(S),'worst',[i for i,a in enumerate(norms) if a==C])
    assert lb==len(S)
    return lb
def one(q):
    n=q+1;m=n//2;h,D=design(1,q)
    z=Q(2**(2*m),comb(2*m,m))-(n%2==0)
    # Rebuild edge blocks via affine moments. Invert by elimination without a summation formula.
    ids={}
    for i,a in D.items():
        X=sum(a[n:]);Y=sum(k*x for k,x in enumerate(a[:n]))+sum(k*x for k,x in enumerate(a[n:]))
        ids[i]=(X*n//h,Y*n//(q*h))
    H=[];mu=[]
    for side in [0,n]:
        G=[list(map(Q,D[i]))[side:side+n]+[Q(int(j==k)*h) for k in range(n+1) if k!=m]
           for i,(l,j) in sorted(ids.items(),key=lambda a:a[1]) if l==side and j!=m]
        for i in range(n):
            a=G[i][i];assert a
            G[i]=[x/a for x in G[i]]
            for k in range(n):
                if i!=k and G[k][i]:G[k]=[x-G[k][i]*y for x,y in zip(G[k],G[i])]
        for row in G:mu.append(sum(map(abs,row[n:])))
        if side==0:
            signs=[1 if x>0 else -1 if x<0 else 0 for x in G[m if n%2 else m-1][n:]]
            # The missing equation balances the alternating binomial functional.
            known={k:signs[k-int(k>m)] for k in range(n+1) if k!=m}
            w=sum((-1)**k*comb(n,k)*x for k,x in known.items())
            tail=sum(comb(n,k) for k in range(n+1) if not known.get(k))
            assert abs(w)<=tail
            for k,u in known.items():
                if not u:signs[k-int(k>m)]=-(-1)**k*Q(w,tail)
            X=[dot(r[n:],signs) for r in G]
            assert max(map(abs,X))==z and all(abs(dot(r,X+X))<=h for r in D.values())
    assert max(mu)==z
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    for q in range(1,17):one(q)
    print('q=1..16 edge inverse + full dual PASS')
    audit(7,5,json.loads((root/'input/Proof72.json').read_bytes()))
    for f in sorted((root/'evidence').glob('row-*.json')):
        d=json.loads(f.read_bytes());audit(*d['degrees'],d)
