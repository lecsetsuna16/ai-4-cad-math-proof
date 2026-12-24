"""Independent polar form verifier. Recompute all 108 status decisions, and
check policies by complete histories and single-source lower bounds."""
from fractions import Fraction as F
from itertools import product,combinations
from math import comb
from pathlib import Path
import json,gzip
if not __debug__:raise RuntimeError
def read(k):return json.loads(Path(k+'43.json').read_bytes())
def scale(x,a):return tuple(t*a for t in x)
def plus(a,b):return tuple(x+y for x,y in zip(a,b,strict=True))
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def basis(x):return ((1-x)**3,3*x*(1-x)**2,3*x*x*(1-x),x**3)
def knot(k):
    p,q=F(0),F(0);r=F(1)
    for v in map(int,k):
        r/=2;p+=(v//2)*r;q+=(v%2)*r
    return p,q,r
def polar(p,q,i):
    # Degree 3 coefficient via the multiaffine blossom.
    M=[F(1)]
    for x in [p]*(3-i)+[q]*i:
        Z=[F(0)]*(len(M)+1)
        for j,v in enumerate(M):Z[j]+=(1-x)*v;Z[j+1]+=x*v
        M=Z
    return M
def A(a,w,x,y):
    G=sum(x[1:3])*sum(y[1:3])
    D=w+(1-w)*G
    comps=[x[i]*y[j]*u for u,(i,j) in zip(a,[(1,1),(2,1),(1,2),(2,2)])]
    return 3*D+sum(comps),(comps[0]-comps[1]-comps[2]+comps[3])/20,D
def matrix(n,m,s,t,d):
    return tuple(s*z+t*r for z,r in zip(n,m))+(d,)
def eligible(x,y):
    return all((x-i)**2+(y-i)**2>=F(1,256)for i in [F(1,4),F(3,4)])
def visit(a,t,cert,closed):
    over=cert['state']=='over';assert cert['state']in ('over','below')
    p=F(cert['sq'])
    if over:
        x,y=map(F,cert['at']);assert eligible(x,y) and F(1,8)<min(x,y)<=max(x,y)<F(7,8)
        b,c,d=A(a,F(1),basis(x),basis(y));assert b>3*d and p==(b*b+c*c)/d**2
        assert p>t*t or (p==t*t and closed);return 0
    assert p<t*t or (p==t*t and not closed)
    leaves=set(cert['leaves']);count=0;mx=0
    def rec(k):
        nonlocal mx,count
        if k not in leaves:
            assert len(k)<8
            for i in range(4):rec(k+str(i))
            return
        leaves.remove(k);x,y,h=knot(k)
        for i,j in product(range(4),repeat=2):
            S,T=polar(x,x+h,i),polar(y,y+h,j)
            for w in [F(31,32),F(1)]:
                b,c,d=A(a,w,S,T);assert d>0
                mx=max(mx,(b*b+c*c)/d**2);count+=1
    rec('');assert not leaves and p==mx
    return count
def table(labels,Y,r,poles):
    # An upper bound via replay, a matching lower bound via ONE hard transcript
    # (no appeal to the solver's Bellman recursion).
    def code(x,d):return x if poles and d else ((x+2)*2**d)//16
    cost=[]
    for j in labels:
        D=[0]*4;node=r['tree']
        while isinstance(node,dict):
            i=node['ask'];D[i]+=1
            node=node['responses'][str(code(Y[j][i],D[i]))][1]
        assert node==labels[j];cost.append(sum(D))
    L=1 if poles else 3;local={};fixed=100;tot={}
    for D in product(range(L+1),repeat=4):
        U={}
        for j in labels:
            word=tuple(code(a,d)for a,d in zip(Y[j],D))
            U.setdefault(word,[]).append(j)
        full=True
        for g in U.values():
            y=set(labels[j]for j in g)
            name='mixed' if len(y)>1 else next(iter(y))
            tot[name]=tot.get(name,0)+1
            if len(y)>1:full=False
            else:
                for j in g:local[j]=min(local.get(j,100),sum(D))
        if full:fixed=min(fixed,sum(D))
    assert fixed==r['fixed']and tot==r['histories']
    assert all(r['local'][str(j)][0]==local[j]for j in labels)
    assert max(cost)==r['online']==max(local.values())
def run():
    P=read('VectorInput');V=read('Vector');T=read('Table')
    H=json.loads(gzip.decompress(Path('Nets43.json.gz').read_bytes()))
    n,m=[tuple(map(F,v))for v in P['frame']]
    assert dot(n,n)==dot(m,m)==1 and dot(n,m)==0
    assert P['rim']==['31/32','1'] and P['base']=='3' and P['cross']=='1/20'
    assert P['order']==[[1,1],[2,1],[1,2],[2,2]] and P['signs']==[1,-1,-1,1]
    assert P['U']==['1/8','7/8'] and P['trimDisks']==[['1/4','1/4','1/16'],['3/4','3/4','1/16']]
    Y=[tuple(map(F,s['key']))for s in V]
    assert set(Y)==set(product(*(list(map(F,t))for t in P['modes'])))and len(Y)==len(set(Y))==36
    hard={};gap={};nrows=0;root=0;box=0;basic=0
    for j,(a,r,h)in enumerate(zip(Y,V,H['vector'],strict=True)):
        w=F(H['weight']);assert F(31,32)<=w<1
        h=[tuple(map(F,v))for v in h]
        assert min(v[-1]for v in h)>0
        # Check every Cartesian numerator over the whole bicubic polynomial.
        for x,y in product([F(i,3)for i in range(4)],repeat=2):
            z=[i*k for i,k in product(basis(x),basis(y))]
            b,c,d=A(a,w,basis(x),basis(y))
            v=matrix(n,m,b,c,d)
            s=tuple(dot(t,z)for t in zip(*h))
            assert s==(4*x*d+v[0]/1000,2*y*d+v[1]/1000,F(2,25)*x*y*d+v[2]/1000,d)
        for u,l,t,e in P['old']:
            for w in [F(31,32),F(1)]:
                b,c,d=A(a,w,basis(F(u)),basis(F(l)))
                assert eligible(F(u),F(l)) and abs(b/d-F(t))<=F(e)
        for i,k in enumerate([F(9,2),F(5),F(11,2)]):nrows+=visit(a,k,r['proof'][i],i==2)
        lo,mid,hi=[s['state']for s in r['proof']]
        hard[j]='reject'if mid=='over'else'accept'
        if lo=='below':gap[j]='accept'
        if hi=='over':gap[j]='reject'
        # Same histories. Check inexpensive root-only relaxations.
        if mid=='below':
            basic+=1
            W=[matrix(n,m,*A(a,w,[int(k==i)for k in range(4)],[int(k==j0)for k in range(4)]))
                  for i,j0,w in product(range(4),range(4),[F(1),F(31,32)])]
            root+=int(max(dot(v[:3],v[:3])/v[3]**2 for v in W)<=25)
            box+=int(sum(max(abs(v[k])/v[3]for v in W)**2 for k in range(3))<=25)
    for k,L in [('hard',hard),('gap',gap)]:
        for v in ['poles','bits']:table(L,Y,T[k+v],v=='poles')
    for r in T['refill']:
        I=r['known'];a=Y[r['baseline']]
        assert all(x==(max(Y)[i] if i in I else 0)for i,x in enumerate(a))
        allowed=[j for j,v in enumerate(Y) if all(v[i]==max(Y)[i]for i in I) and hard[j]=='accept']
        assert (r['completion']in allowed)if allowed else (r['completion']is None)
        assert bool(allowed)==(len(I)<=2)
        assert (r['baseline']in allowed)==r['baseline_ok']
        assert r['needed_exception']==(I==[0,1])
    print('vector rows',nrows,'hard accepted by box/paired root/all leaves',box,root,basic,'promised rows',len(gap))
    print('All direct polar proofs, complete paths, replacement costs checked.')
if __name__=='__main__':run()
