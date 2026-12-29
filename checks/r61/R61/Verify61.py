"""Rebuild with tensor Bernstein expansion and exact polynomial identities on triangles.
Independent of the LP and subdivision code. Python 3.11+, no third-party modules.
"""
import sys,json
from fractions import Fraction as F
from math import comb,lcm
from functools import lru_cache
from pathlib import Path
from itertools import product,combinations
root=Path(__file__).resolve().parent
def load(name):return json.loads((root/(name+'.json')).read_bytes())
def c(n,k):return comb(n,k) if 0<=k<=n else 0
def unit(p,x):return [comb(p,i)*x**i*(1-x)**(p-i) for i in range(p+1)]
def b(p,q,x,y):return [a*z for a,z in product(unit(p,x),unit(q,y))]
def dot(X,Y):return sum(x*y for x,y in zip(X,Y,strict=True))
def matrix(p,q):
    n=p+q;H=comb(n,p);D={}
    for i in range(n+1):
        for j in range(n-i+1):
            # Expand a tensor basis in u,v,1-u-v, not by sampling at the control grid.
            a=[F(comb(p,s)*comb(q,t)*c(p-s,j-t)*c(q-t,i-s),comb(n,i)*comb(n-i,j))
               for s,t in product(range(p+1),range(q+1))]
            assert min(a)>=0 and sum(a)==1
            w=tuple(int(x*H) for x in a)
            assert all(F(t,H)==s for t,s in zip(w,a))
            for k,V in [(i*(n+1)+j,w),((n-i)*(n+1)+n-j,w[::-1])]:
                assert D.get(k,V)==V
                D[k]=V
    assert len(D)==len(set(D.values()))==(n+1)**2
    return [D[i] for i in range(len(D))],H
def oldbound(p,q):
    n=p+q
    C={(i,j) for i in range(p) for j in range(q)}
    C|={(n-i,n-j) for i,j in C}
    for i in [0,n]:
        C.update((i,j) for j in range(n+1) if j<q or n-j<q)
        C.update((k,i) for k in range(n+1) if k<p or n-k<p)
    assert len(C)==2*p*q+2+2*min(p,q-1)+2*min(q,p-1)
    return C
def moments(p,q):
    D,h=matrix(p,q);n=p+q
    E,r=matrix(q,p);assert r==h
    for k,row in enumerate(D):
        i,j=divmod(k,n+1)
        assert row==D[-k-1][::-1]
        assert all(row[a*(q+1)+b0]==E[j*(n+1)+i][b0*(p+1)+a] for a,b0 in product(range(p+1),range(q+1)))
        # Multiply by unscaled factorial-moment columns. Check every monomial for both halves.
        for a,t in product(range(p+1),range(q+1)):
            val=sum(x*comb(s//(q+1),a)*comb(s%(q+1),t) for s,x in enumerate(row))
            assert (val>0)==(i>=a and j>=t)
            if t==j and j<=q:
                assert F(val,h*comb(p,a)*comb(q,j))==F(c(min(i,n-j),a),comb(n,j)*comb(n-j,a))
def verify_net(name,beta=F(1),old=False):
    pack=load(name);q=2 if old else pack['q'];n=q+2;D,h=matrix(2,q)
    ids=[(i,j,n-i-j) for i in range(n+1) for j in range(n+1-i)]
    S=set(pack['S']);assert len(S)==len(pack['S']) and S<=set(range(len(D)))
    maxamp=F(0);leaves=0;level=0
    # Precompute function evaluation matrix at the complete affine simplex lattice.
    Y=[[comb(n,i)*comb(n-i,j)*x**i*y**j*z**k for i,j,k in ids] for x,y,z in ids]
    def walk(T,tree,depth):
        nonlocal leaves,level,maxamp
        if old and 'cut' in tree:tree=[*tree['cut'],*tree['children']]
        if isinstance(tree,list):
            assert len(tree) in (4,5)
            i,j=tree[:2];assert 0<=i<j<3
            t=F(tree[4]) if len(tree)==5 else F(1,2);assert 0<t<1
            m=tuple(u+t*(v-u) for u,v in zip(T[i],T[j]))
            for k,v in zip((i,j),tree[2:4]):
                Z=T[:];Z[k]=m;walk(Z,v,depth+1)
            return
        leaves+=1;level=max(level,depth)
        A=tree['proof' if old else 'weights'];assert len(A)==len(ids)
        P=[]
        for R in A:
            J=[i for i,t in R];w=[F(t) for i,t in R]
            assert set(J)<=S and len(J)==len(set(J)) and sum(w)==1
            a=sum(map(abs,w));assert a<=beta
            maxamp=max(maxamp,a)
            P.append([dot(w,col)/h for col in zip(*(D[i] for i in J))])
        # Multiplication with cleared denominators at independent unisolvent points
        scale=lcm(*(v.denominator for row in P for v in row))
        vals=[[int(v*scale) for v in a] for a in zip(*P)]
        for r,w in zip(ids,Y):
            x,y=[dot(r,col)/n for col in zip(*T)]
            assert all(e.numerator*scale*n**n==dot(a,w)*e.denominator for a,e in zip(vals,b(2,q,x,y),strict=True))
    trees=pack['G' if old else 'trees'];assert len(trees)==2
    for z,tree in enumerate(trees):
        t=F(z);T=[(1-t,t),(t,1-t),(t,t)]
        walk(T[2:]+T[:2] if old else T,tree,0)
    print(name,len(S),'leaves',leaves,'depth',level,'rows',leaves*len(ids),'gain',str(maxamp),float(maxamp))
    return frozenset(S)
def cuts(q,doc,beta=F(1),old=False):
    D,h=matrix(2,q);groups=[]
    for x,y,m,v in load(doc)['cuts']:
        x,y=F(x,m),F(y,m);assert min(x,y)>=0 and max(x,y)<=1
        peak=dot(b(2,q,x,y),v)
        assert peak>0
        W=[F(dot(a,v),h) for a in D]
        G=frozenset(i for i,v0 in enumerate(W) if abs(v0)*beta>=peak)
        assert G and beta*max(abs(t) for i,t in enumerate(W) if i not in G)<peak
        if beta>1:assert F(1011,1000)*max(abs(t) for i,t in enumerate(W) if i not in G)<peak
        groups.append(G)
        if old:
            assert min((x-a)**2+(y-bb)**2 for a,bb in [(F(7,16),F(7,16)),(F(11,16),F(9,16))])>=F(1,32)**2
    return set(groups)
def railcheck(q):
    # Independent enumeration of allowed gaps by stationary point of the chord error.
    n=q+2;needed=[]
    for m in range(3,n+1):
        for k,l in combinations(range(m+1),2):
            X=F(m*(k+l-1),2*(m-1));assert k<=X<=l
            if (X-k)*(l-X)>X*(1-X/m):
                a=frozenset(i*(n+1)+(n-m) for i in range(k+1,l))
                needed.extend([a,frozenset((n+1)**2-1-i for i in a)])
    groups=set(needed)
    for j in range(n+1):
        if q>=3 or j!=2:
            for i in [0,n]:groups.add(frozenset([i*(n+1)+j]))
    for j in range(n-1):
        for i in [(n+1)+j,(n-1)*(n+1)+n-j]:groups.add(frozenset([i]))
    return groups
def choices(q,cuts0):
    C={next(iter(h)) for h in cuts0 if len(h)==1}
    M=set(range((q+3)**2))-C
    B=[a for a in cuts0 if not C&a]
    for i in range(len(M)+1):
        out=[frozenset(C|set(v)) for v in combinations(sorted(M),i) if all(g.intersection(v) for g in B)]
        if out:
            print('singles, groups, min, survivors',len(C),len(B),len(C)+i,len(out))
            return set(out)
def reverse(q,S):return frozenset((q+3)**2-1-i for i in S)
def check_dual(q):
    D,h=matrix(2,q);used=set();gaps=[]
    for X,Y,V,K in load('dual'+str(q)):
        x,y=F(X),F(Y);v=list(map(F,V))
        assert 0<=x<=1 and 0<=y<=1 and len(v)==3*(q+1)
        a=dot(b(2,q,x,y),v)
        H={i for i,r in enumerate(D) if abs(dot(r,v))>h}
        assert a>1 and H and H==set(K) and not used&H
        gaps.append(a-1)
        used.update(H)
    from Layers61 import bounds
    assert len(gaps)==(20 if q==2 else bounds(q)[0])
    print('opposite pairs',q,len(gaps),'min excess',min(gaps))
def main():
    for q in range(2,8):check_dual(q)
    for p,q in product(range(1,41),repeat=2):oldbound(p,q)
    for p,q in product(range(1,6),range(1,8)):moments(p,q)
    orig=verify_net('base/fan',old=True)
    O=cuts(2,'base/lower',old=True)
    assert len(O)==20 and sum(map(len,O))==len(set().union(*O)) and all(g&orig for g in O)
    for q in [2,3,4]:
        G=railcheck(q)
        if q==2:G|=cuts(q,'cuts2')
        want=choices(q,G)
        assert len(want)==4 and all(len(x)=={2:20,3:28,4:36}[q] for x in want)
        T={verify_net(f.stem) for f in sorted(root.glob(f'blend{q}*.json'))}
        if q==2:
            T.add(orig);T|={frozenset(i//5+5*(i%5) for i in h) for h in T}
        T|={reverse(q,s) for s in T}
        assert T==want
        if q>2:
            from Layers61 import check_table
            for L in T:check_table(q,L)
        print('all optimal fixed sets',q,'intersection',len(frozenset.intersection(*T)))
    G=cuts(3,'cuts101',F(101,100))
    want=choices(3,G)
    T=verify_net('best101',F(101,100))
    assert T in want and len(T)==27 and 14 not in T and 27 not in T
    J=verify_net('relax',F(101,100));assert set(range(36))-J=={14}
    assert set(int(f.stem[-1]) for f in root.glob('extra?.json'))=={5,6,7}
    for f in sorted(root.glob('extra?.json')):
        q=int(f.stem[-1]);S=verify_net(f.stem)
        check_table(q,S)
    if __name__=='__main__':
        from Layers61 import run
        import Compare61
        run();Compare61.regress()
        for p,q in product(range(1,7),range(1,17)):Compare61.check(p,q)
        assert Compare61.check(7,5)==F(221,4356)
        print('96 Gram tests + 7,5 PASS')
    from Query61 import weights,estimate
    for q,loose in [(k,False) for k in range(2,8)]+[(3,True)]:
        D,h=matrix(2,q)
        for x,y in [(F(1,7),F(3,8)),(F(0),F(1)),(F(1,2),F(1,2)),(F(7,8),F(5,6))]:
            row=weights(q,x,y,loose)
            assert [sum(D[i][j]*v for i,v in row.items())/h for j in range(3*(q+1))]==b(2,q,x,y)
            assert estimate(q,x,y,[F('5.05')]*len(row),loose)==F('5.05')
    print('rational coverage and queries PASS')
if __name__=='__main__':main()
