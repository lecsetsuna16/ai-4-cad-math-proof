"""Rebuild polynomial moments independently; prices, prefix boxes, task answers."""
from Codec57 import *
from functools import lru_cache
assert __debug__
def independent():
    c=lambda n,k:comb(n,k) if 0<=k<=n else 0
    T=[[Q(c(i,a)*c(j,b)*c(6-i-j,3-a-j+b),20) for a,b in product(range(4),repeat=2)] for i in range(7) for j in range(7-i)]
    T=T+[r[::-1] for r in T]
    assert T==D()
    assert len(L['selection'])==21 and max(sum(abs(Q(v)) for _,v in y) for y in L['decoder'])==Q(2401,435)
    for i,y in enumerate(L['decoder']):
        assert [sum(Q(v)*T[k][j] for k,v in y) for j in range(16)]==[int(i==j) for j in range(16)]
    E=json.loads((root/'examples.json').read_bytes());assert len(E)==11
    for item in E:
        H=tuple(map(Q,item['x']))
        assert all(h==H[0]+2*(i==6) for i,h in enumerate(H))
        peak=H[0]+Q(32,81);truth='pass' if peak<=5 else 'reject'
        decisions=[]
        for mode in ['mother','triangle']:
            wire=bytes.fromhex(item[mode])
            A=H if mode=='mother' else [sum(x*y for x,y in zip(T[i],H)) for i in L['selection']]
            b=16 if mode=='mother' else 12
            p=''.join(format(v.numerator*(2**b)//(v.denominator*8),'0%db'%b) for v in A)
            assert wire==int(p,2).to_bytes(32,'big')
            P,s=read(wire,mode)
            assert max(abs(h-y) for h,y in zip(P,H))<=s
            act,l,r=classify(wire,mode)
            assert l<=peak<=r and act in ['open',truth]
            decisions.append(act)
        print(float(peak),*decisions)
def tree():
    # two-bit selector (MSB then LSB), four independent correction slots
    U=tuple(product((0,1),repeat=6))
    y=lambda v:v[2+2*v[0]+v[1]]
    def same(S):return len(set(map(y,S)))==1
    @lru_cache(None)
    def dp(S,T):
        if same(S):return 0
        return min(1+max(dp(tuple(v for v in S if v[i]==z),tuple(k for k in T if k!=i)) for z in [0,1])
                   for i in T if i!=1 or 0 not in T)
    from itertools import combinations
    def sep(J):return all(y(x)==y(w) or any(x[j]!=w[j] for j in J) for x in U for w in U)
    fixed=min(n for n in range(7) if any(sep(J) for J in combinations(range(6),n)))
    assert (fixed,dp(U,tuple(range(6))))==(6,3)
    for v in U:
        h=[4*(2*v[0]+v[1]==i)+2*v[i+2] for i in range(4)]
        assert (max(h)>5)==bool(y(v))
    print('64 records, fixed 6 adaptive 3')
if __name__=='__main__':independent();tree()
