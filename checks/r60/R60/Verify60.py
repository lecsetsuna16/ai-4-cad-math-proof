"""Python standard library. Independent blossom and minimax verification, no LP calls."""
from fractions import Fraction as Q
from math import comb
from itertools import product,combinations
from pathlib import Path
import json
assert __debug__
root=Path(__file__).resolve().parent
def load(f):return json.loads((root/(f+'.json')).read_bytes())
def blossom(P,p,q):
    n=p+q
    def weights(z):
        B=[Q(1)]
        for x in z:
            B=[a*(1-x)+b*x for a,b in zip(B+[0],[0]+B)]
        return B
    W=[Q(0)]*((p+1)*(q+1))
    for I in combinations(range(n),p):
        x=weights([P[i][0] for i in I]);y=weights([v for j,(u,v) in enumerate(P) if j not in I])
        for k,(a,b) in enumerate(product(x,y)):W[k]+=a*b
    return tuple(x/comb(n,p) for x in W)
def mat(i,j):
    if i+j<=4:P=[(1,0)]*i+[(0,1)]*j+[(0,0)]*(4-i-j)
    else:P=[(0,1)]*(4-i)+[(1,0)]*(4-j)+[(1,1)]*(i+j-4)
    return blossom(P,2,2)
D=[mat(i,j) for i,j in product(range(5),repeat=2)]
assert len(set(D))==25 and all(sum(a)==1 and min(a)>=0 for a in D)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def upper():
    d=load('fan');S=set(d['S'])
    assert len(S)==20 and d['n']==4 and len(d['G'])==2
    def visit(T,H):
        if 'proof' in H:
            X=H['proof'];assert len(X)==15
            for j,(i,k) in enumerate((i,k) for i in range(5) for k in range(5-i)):
                Z=blossom([T[0]]*i+[T[1]]*k+[T[2]]*(4-i-k),2,2)
                w=[(l,Q(a)) for l,a in X[j]]
                assert all(l in S and 0<=l<25 and a>0 for l,a in w) and sum(a for l,a in w)==1
                assert Z==tuple(sum(a*D[l][k] for l,a in w) for k in range(9))
            return 1
        i,j=H['cut'];assert 0<=i<j<3 and len(H['children'])==2
        m=tuple((x+y)/2 for x,y in zip(T[i],T[j]))
        v=0
        for k,r in zip((i,j),H['children']):
            U=list(T);U[k]=m;v+=visit(U,r)
        return v
    cnt=[visit([(l,l),(1-l,l),(l,1-l)],z) for l,z in zip([Q(0),Q(1)],d['G'])]
    print('all triangular pieces',cnt,'identities',sum(cnt)*15)
    return S
def lower(S):
    Gamma=Q('0.10005');eps=Q('0.1');base=5-Gamma;history=base+eps
    assert history*20000==99999
    C=[];ratios=[]
    for i,j,n,z in load('lower')['cuts']:
        x,y=Q(i,n),Q(j,n)
        assert 0<=x<=1 and 0<=y<=1 and all((x-u)**2+(y-v)**2>Q(1,32)**2 for u,v in [(Q(7,16),Q(7,16)),(Q(11,16),Q(9,16))])
        a=blossom([(x,y)]*4,2,2)
        V=[abs(dot(d,z)) for d in D];b=dot(a,z)
        G={k for k,h in enumerate(V) if h>=b};assert G and G&S
        m=max(h for h in V if h<b);assert m>0
        B=[history+eps*Q(t,m) for t in z]
        assert min(B)>=4 and max(B)<=6
        assert all(abs(dot(D[k],B)-history)<=eps for k in set(range(25))-G)
        assert dot(a,B)>=5+Gamma
        ratios.append(b/m);C.append(G)
    assert len(C)==20 and sum(map(len,C))==len(set().union(*C)) # disjoint necessary groups
    print('groups',C,'minimum gain',min(ratios))
    assert min(ratios)==Q(4101,4096)
    # Direct mother, remove any slot. Center the perturbation at the peak of that basis.
    for k in range(9):
        i,j=divmod(k,3);u,v=Q(i,2),Q(j,2)
        assert all((u-x)**2+(v-y)**2>Q(1,32)**2 for x,y in [(Q(7,16),Q(7,16)),(Q(11,16),Q(9,16))])
        w=blossom([(u,v)]*4,2,2)[k];assert w>=Q(1,4) and base+2*Gamma/w<=6
def mandatory(p,q):
    n=p+q
    C={(i,j) for i in range(p) for j in range(q)}
    C|={(n-i,n-j) for i,j in C}
    for x in [0,n]:
        C|={(x,j) for j in range(n+1) if min(j,n-j)<q}
        C|={(i,x) for i in range(n+1) if min(i,n-i)<p}
    assert len(C)==2*p*q+2+2*min(p,q-1)+2*min(q,p-1)
    return C
def lower_order():
    # Algebra of the corner certificate. Slot population: (1,0),(0,1),(0,0) or reflected.
    for p,q in product(range(1,10),repeat=2):
        n=p+q;mandatory(p,q)
        for a,b in product(range(p),range(q)):
            # All higher moments needed can be assigned to distinct argument slots.
            for i,j in product(range(a,n+1),range(b,n+1)):
                union=min(i+j,n)
                if i>a:assert union>=a+1+b
                if j>b:assert union>=a+b+1
    n=12;idx=[(i,j) for i in range(n+1) for j in range(n+1-i)]
    idx+=[(n-i,n-j) for i,j in idx]
    C=mandatory(7,5);V={idx[i] for i in load('prior72')}
    assert (len(C),len(V),len(C-V))==(90,72,46)
    print('7,5 needed at least',len(C),'missing from original 72',len(C-V))
def menu():
    assert all(72*sum(j**4 for j in range(1,k+1)) < M**2 for k,M in ((7,581),(5,266)))
    def loss(a,b):return Q(22,7)**2/8*(Q(581,a*a)+Q(266,b*b))+Q(2340,65536)
    assert loss(54,39)<Q(1,2)
    print('task addresses',18*55*40,'loss um',float(loss(54,39)))
if __name__=='__main__':
    assert Q(8,2**18)<Q(1,20000) and Q(2,2**18)<Q(1,4)-Q(2,32)
    S=upper();lower(S);lower_order();menu()
    import Trial60,Second60
    assert Trial60.play()==(root/'packets.json').read_text(encoding='ascii')
    Second60.run()
    print('PASS 60')
