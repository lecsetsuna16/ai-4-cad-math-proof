from Rank58 import *
assert __debug__
for name in ['star24','star25','star33','fixed-2-4-41-10','fixed-2-4-4-1']:
    d=json.loads((root/(name+'.json')).read_bytes())
    audit(*d['degrees'],d)
    if 'budget' in d:print('attained',max(sum(abs(Q(a)) for i,a in row) for row in d['decoder']))
def full(p,q):
    n=p+q;h=comb(n,p);r=(p+1)*(q+1);H=(n+1)*(n+2)//2
    def base(i,j):
        return [Q(comb(p,a)*comb(q,b)*choose(p-a,j-b)*choose(q-b,i-a),comb(n,i)*comb(n-i,j)) for a in range(p+1) for b in range(q+1)]
    D=[base(i,j) for i in range(n+1) for j in range(n+1-i)]
    D=D+[x[::-1] for x in D];L=plan(p,q)
    assert len(set().union(*(set(t) for t in L)))==r
    for k,z in enumerate(L):
        w=[Q(0)]*r
        for j,c in z.items():
            for m,a in enumerate(D[j]):
                if a:w[m]+=a*c
        assert w==[int(i==k) for i in range(r)]
    R=math.isqrt(q)
    v=[(-1)**j*Q(max(0,R**2-(j-q//2)**2)**p,comb(q,j)) for j in range(q+1)]*(p+1)
    assert max(map(abs,v))/max(abs(dot(v,b)) for b in D)==lower(p,q)
for p in range(1,5):
    for q in range(1,9):full(p,q)
print('32 complete products and full witness images')
for row in json.loads((root/'scales.json').read_bytes()):
    r=cost(row['p'],row['q']);assert r['used']==r['d'] and r['norm']>=r['lower']
    assert json.loads(json.dumps(r,default=str))==row
from Face58 import exposed
exposed()
print('PASS 58')
