"""Independent exact proof audit. No calls to the optimizer or de Casteljau generator."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json,gzip,math,time
if not __debug__:raise RuntimeError
data=json.loads(gzip.decompress(Path('Continuous43.json.gz').read_bytes()))
P=data['library'];M=data['unit'];L=(0,0,-2*M,-2*M);H=(31*M//5,31*M//5,22*M//5,22*M//5)
def possible(i,x):
    # Check the actual endpoint prefixes. Prefix order on scalars is monotone.
    n=2**len(x);j=int(x or '0',2)
    return (L[i]+2*M)*n//(16*M)<=j<=(H[i]+2*M)*n//(16*M)
def admissible(v,s):
    assert len(v)==len(s)==4
    for x,l,h,d in zip(v,L,H,s):
        assert l<=x<=h and (x+2*M)*(2**len(d))//(16*M)==int(d or '0',2)
def lohi(s):
    assert len(s)==4
    vals=[]
    for i,x in enumerate(s):
        assert possible(i,x)
        r=F(16*M,2**len(x));a=r*int(x or '0',2)-2*M
        vals.append((max(a,L[i]),min(a+r,H[i])))
    return tuple(zip(*vals))
@lru_cache(None)
def blossom(a,d,i):
    # Coefficient of index i after restricting a cubic to [a/d,(a+1)/d].
    # Numerators are coefficients of product ((d-t)+t Z), scaled by d^3.
    arr=[1]
    for k in range(3):
        t=a+int(k<i);arr=[(arr[j]*(d-t)if j<len(arr)else 0)+(arr[j-1]*t if j else 0) for j in range(len(arr)+1)]
    assert min(arr)>=0 and sum(arr)==d**3
    return arr[1:3]
def gap(x,y,d,v,w,h):
    A,B=x;C,D=y
    mass=(A+B)*(C+D);den=w*d**6+(4096-w)*mass
    a=v[0]*A*C;b=v[1]*B*C;c=v[2]*A*D;e=v[3]*B*D
    W=20*M*den;assert W>0
    lon=3*W+20*4096*(a+b+c+e)
    lat=4096*(a-b-c+e)
    return (2*lon)**2+(2*lat)**2-(h*W)**2
def verify(u):
    v,w,h,side,proof=u
    assert w in [3968,4032,4095,4096] and h in [9,11] and side in [-1,1]
    assert all(l<=x<=r for x,l,r in zip(v,L,H))
    if side==1:
        i,j,d=proof
        assert min(i,j)*8>d and max(i,j)*8<7*d
        assert all(16*((4*i-p*d)**2+(4*j-p*d)**2)>=d*d for p in [1,3])
        assert gap(blossom(i,d,0),blossom(j,d,0),d,v,w,h)>0
        return 1
    S=set(proof);assert len(S)==len(proof)
    def rec(k,i,j,d):
        if k in S:
            S.remove(k)
            for s,t in product(range(4),repeat=2):
                assert gap(blossom(i,d,s),blossom(j,d,t),d,v,w,h)<0
            return
        assert d<128
        for p,q in product([0,1],repeat=2):
            rec(k+str(2*p+q),2*i+p,2*j+q,d*2)
    rec('',0,0,1);assert not S;return 16*len(proof)
def pair(s,ids):
    g,b=map(P.__getitem__,ids)
    assert g[1:4]==[4032,9,-1] and b[1:4]==[4032,11,1]
    for z in [g,b]:admissible(z[0],s)
def terminal(s,i):
    a,w,h,sig,p=P[i];low,high=lohi(s)
    if sig<0:
        assert w==3968 and h==11 and tuple(a)==high
        return 'accept'
    assert w==4096 and h==9 and tuple(a)==low
    return 'reject'
def existence(r,s,declared):
    if 'valid'in r:
        a,w,h,d,_=P[r['valid']];admissible(a,s);assert 3968<=w<4096
        assert (h,d)==((9,-1)if declared=='accept'else (11,1))
        return 1
    x,y=r['conflict']
    assert terminal(s,x)=='reject' and terminal(s,y)=='accept'
    return 0
def run():
    assert M==5120 and data['weightUnit']==4096
    n=sum(verify(k)for k in P)
    b=data['adaptive'];root=('',)*4
    labels=Counter()
    def follow(s,d):
        if 'stop'in d:
            assert d['stop']==terminal(s,d['certificate'])
            assert existence(d,s,d['stop'])
            return [sum(map(len,s))]
        i=d['field'];assert 0<=i<4
        assert set(d['next'])=={v for v in '01'if possible(i,s[i]+v)}
        return sum([follow(s[:i]+(s[i]+v,)+s[i+1:],t)for v,t in d['next'].items()],[])
    assert data['policy']==json.loads(Path('Policy43.json').read_bytes())
    depth=follow(root,data['policy']);assert max(depth)==b
    G=data['worstLower']
    assert ',,,'in G
    for word,u in G.items():
        j=tuple(word.split(','));lohi(j);k=sum(map(len,j))
        assert k<b
        if k==b-1:pair(j,u['pair']);continue
        d=u['choice'];assert set(d)==set('0123')
        for i,x in d.items():
            a=list(j);a[int(i)]+=str(x);assert x in (0,1) and ','.join(a)in G
    U=data['staticDepths'];q=sum(U);A=data['staticLeaves']
    def allwords(i,d):
        return [bin(z+2**d)[3:] for z in range(2**d)if possible(i,bin(z+2**d)[3:])]
    assert set(A)=={','.join(s)for s in product(*(allwords(i,d)for i,d in enumerate(U)))}
    valid=sum(existence(data['staticFeasibility'][s],s.split(','),terminal(s.split(','),k))for s,k in A.items())
    print('static promise-compatible',valid,'promise conflicts excluded',len(A)-valid)
    K=set()
    for s,g in data['staticExcluded'].items():
        w=s.split(',');t=tuple(map(len,w));assert sum(t)==q-1 and min(t)>=0
        K.add(t);pair(w,g)
    assert len(K)==math.comb(q+2,3)
    # The fixed old report along n holds throughout the continuous prior.
    assert 3-F(2*32*9*7,31*256)>=F(9,4) and 3+F(31*32*9*7,5*31*256)<=F(19,4)
    assert 3+F(31*32*9*7,5*31*256)*F(401,400)<5
    assert 3-2-F(31,5*400)>0
    print(len(P),'geometric proofs',n,'exact tests, adaptive',b,'leaves',len(depth),'DAG',len(G),'terminal',sum('pair'in u for u in G.values()))
    print('fixed',U,'cost',q,'leaves',len(A),'allocations excluded',len(K))
if __name__=='__main__':run()
