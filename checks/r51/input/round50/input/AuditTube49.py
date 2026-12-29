"""Independent tensor products, interval bounds, inverse-function and packing certificates."""
from VerifyGeom49 import *
from itertools import permutations

def scaledSquared(S):return max(F(n2(v[:3]),v[3]*v[3]) for v in S)
def products(Z,Y,m,n):
    # multiply two Bernstein nets in binomial-scaled power coordinates
    h=2*m-1;k=2*n-1
    R=[[0]*4 for _ in range(h*k)]
    def coeffs(P):
        for i,row in enumerate(P):
            u,v=divmod(i,n)
            yield (u*k+v,[comb(m-1,u)*comb(n-1,v)*z for z in row])
    for i,a in coeffs(Z):
        for j,b in coeffs(Y):
            c=R[i+j]
            for s in range(3):c[s]+=a[s]*b[3]-b[s]*a[3]
            c[3]+=a[3]*b[3]
    f=[comb(h-1,i)*comb(k-1,j) for i,j in product(range(h),range(k))]
    z=lcm(*f)
    return [tuple(a*(z//t) for a in v) for v,t in zip(R,f)]

def up(s):
    k=isqrt(s.numerator*10**12//s.denominator)
    if k*k*s.denominator<s.numerator*10**12:k+=1
    return F(k,10**6)
def dif(P,m,n,j):
    for a in range(m-(not j)):
        for b in range(n-j):
            l=a*n+b
            yield (l,l+(1 if j else n))
def cap(P,m,n,B):
    R=up(scaledSquared(P));low=min(v[3] for v in P)
    assert low>0
    U=[R]
    for j in [0,1]:
        L=[tuple(x-y for x,y in zip(P[a],P[b])) for a,b in dif(P,m,n,j)]
        step=(B[2*j+1]-B[2*j])/([m,n][j]-1)
        s=up(F(max(n2(h[:3]) for h in L),low**2))+R*max(abs(h[3]) for h in L)/low
        U.append(up((s/step)**2))
    return U
def change(P,Q,m,n,B):
    a,b=[[v[3] for v in H] for H in (P,Q)]
    gap=[x*b[0]-y*a[0] for x,y in zip(a,b)]
    U=[]
    for j in [0,1]:
        def delta(Y):
            return max(abs(Y[x]-Y[y]) for x,y in dif(Y,m,n,j))
        v=max(b)*delta(gap)+max(map(abs,gap))*delta(b)
        v=F(v,min(a)*b[0]*min(b))*([m,n][j]-1)/(B[2*j+1]-B[2*j])
        U.append(up(v*v))
    return U
def verify_tube(g,src,t):
    boxes,m,n,c,tab=src
    pref=t['pref'];assert all(x.startswith(y) for x,y in zip(pref,g['prefix'],strict=True))
    mid=tuple(F(2*int(v or '0',2)+1,2<<len(v)) for v in pref)
    allrows=[]
    for i,(B,Z,h) in enumerate(zip(boxes,tab,t['blocks'],strict=True)):
        assert h['block']==i and 'out' not in h
        C=table(Z,mid);jets=[];logs=[]
        for p in vertices(pref):
            M=table(Z,p)
            logs.append(change(M,C,m,n,B))
            if t['ref']=='midpoint':
                jets.append(cap(products(M,C,m,n),2*m-1,2*n-1,B))
            else:
                P=[tuple(a+b*y[3] for a,b in zip(y,c))+(y[3],) for y in M]
                jets.append(cap(P,m,n,B))
        r,u,v=[max(z) for z in zip(*jets)]
        a,b=[max(z) for z in zip(*logs)]
        assert (a,b)==V(h['log']) and (r,u,v)==V(h['vertex'])
        assert (r,u+r*a,v+r*b)==V(h['cap'])
        allrows.append(V(h['cap']))
    assert tuple(map(max,zip(*allrows)))==V(t['maxima'])
def det(A):
    n=len(A)
    return sum((-1)**sum(j<k and p[j]>p[k] for j in range(n) for k in range(n))
               *prod(row[j] for row,j in zip(A,p)) for p in permutations(range(n)))
def rank(g,s):
    m=V(s['parameters']);Q=controls(g);n=len(m)
    def polar(x,q):return eval4(g,pt(Q,x),q)
    assert all(0<v*(1<<len(a))-int(a or '0',2)<1 for v,a in zip(m,g['prefix']))
    Y=[]
    for q,t in s['addresses']:
        q=V(q);assert kept(g,None,q)
        p=polar(m,q);u=[]
        for i in range(n):
            def v(b):return polar(m[:i]+(F(b),)+m[i+1:],q)
            a,b=v(0),v(1)
            u.append((b[t]*a[3]-a[t]*b[3])/p[3]**2)
        Y.append(tuple(u))
    assert len(Y)==n and list(map(V,s['rows']))==Y and det(Y)==F(s['det'])!=0
def audit(G,S,U,J):
    for k,r in G.items():
        g=r['chart'];v=U[k]
        for t in [v['registered'],v['coarse']]+v['fine']+v.get('at_depth3',[]):verify_tube(g,S[k],t)
        rank(g,J['ranks'][k])
    a=U['T']['at_depth3']
    assert sorted(t['pref'][2] for t in a)==[format(i,'03b') for i in range(8)]
    assert all(t['pref'][:2]==['01','01'] and F(t['maxima'][0])<F(1,5) and t['flag'] is None for t in a)
    g=G['T']['chart']
    assert sum(len(t['points']) for t in J['packs'])==9 and len(J['packs'][0]['points'])==5
    assert [x['cut'] for x in J['packs']]==[0,1]
    for r in J['packs']:
        q=V(r['q']);assert kept(g,r['cut'],q)
        A=[]
        for x in map(V,r['points']):
            assert all(int(s or '0',2)<=y*(1<<len(s))<1+int(s or '0',2) for y,s in zip(x,g['prefix']))
            A.append(deviation(g,x,q))
        assert min(n2([x-y for x,y in zip(z,v)]) for i,z in enumerate(A) for v in A[:i])==F(r['minimum2'])>F(2,5)**2
    print('PASS: pointwise and first-derivative tubes, rank minors, 5+4 disjoint balls.')
