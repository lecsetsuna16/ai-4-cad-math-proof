"""Clean R64 rerun, no old ZIP or optimisation library required."""
from fractions import Fraction as Q
from math import comb,prod
from pathlib import Path
import csv,json
import Design64 as D
import VerifyBox as C
import VerifyLine as L
import Prefix64
import VerifySquare as B
home=Path(__file__).resolve().parent
def references():
    # Dellar (8) in one spatial dimension, rechecked as degree-four polynomial identities
    for r in [Q(i,4) for i in range(-2,3)]:
        t=Q(1,3);f=[]
        for j in range(-2,3):
            u=[Q(1,2),Q(1,6),Q(1,12)][abs(j)]
            v=u*(1+r*j+(t+r*r-1)*(j*j-1)/2+
                  (r*(3*t+r*r)-3*r)*(j**3-3*j)/2+
                  (3*t*t+6*t*r*r+r**4-4*(t+r*r)+1)*(j**4-4*j*j+1)/2)
            y=-r if j<0 else r
            p=[(r**4-3*r*r+Q(8,3))/4,(1+y)**2*(1+y-y*y)/6,y*y*(1+y)**2/24]
            assert v==p[abs(j)];f.append(v)
        assert [sum(b*i**k for i,b in zip(range(-2,3),f)) for k in range(5)]==[1,r,r*r+t,r**3+r,r**4+2*r*r+t]
    for y in (Q(0),Q(1,3),Q(1),Q(4,3),Q(2)):
        # y=variance/step^2
        a=(3*y*y-y)/24;b=(4*y-3*y*y)/6;c=1+(3*y*y-5*y)/4
        assert (2*a+2*b+c,8*a+2*b,32*a+2*b)==(1,y,3*y*y)
    print('D1Q5 and centred lattice equations PASS')
def incompatible_lift():
    x=Q(1,4);t=x**4*(1-x)
    A=[comb(5,j)*(x**j*(1-x)**(5-j)-(-1)**j*t) for j in range(6)]
    assert min(A)>=0 and all(sum(w*comb(j,k) for j,w in enumerate(A))==comb(5,k)*x**k for k in range(5))
    Z=[6*(1-x)*w/(6-j) for j,w in enumerate(A)]
    p=1-sum(Z);assert p==-Q(1,512)
    assert all(sum(w*comb(j,k) for j,w in enumerate(Z+[p]))==comb(6,k)*x**k for k in range(6))
    # Vanishing product expectation. Either endpoint obtains zero weight.
    for e in (0,6):
        W=D.lag(6,Q(1,2),[1,2,3,4,5,e])
        assert W[e]==0
        check_w(6,Q(1,2),W)
    print('unconstrained lift failed',p,'zero sign test passed')
def tail():
    M=300001;x=Q(790695,10**7);j=23573;limit=23870
    assert 3*23721*(300000-23721)-65536*300000==42477
    A=Q(1,2);U=Q(65536,3)
    assert all(148*t-Q(149,4)-t*t/149>0 for t in [A,U])
    assert M*x<23721 and 3*M*x*(1-x)<65536 and 0<x<Q(1,2)
    W=(M-1)*x*(1-x);z=(M-1)*x;F=W+(z-j)*(z-j-1)
    b=z+2*W*(z-j-x)/F
    P=L.val(M,(0,limit,j+1,j+2),-1,x)
    assert b>limit-1 and P==M*x*F*(limit-1-b)<0
    # Also a direct quintic separator if the shared standalone prefix stops at L+1.
    T=L.val(M+1,(0,1,limit+1,j+2,j+3),-1,x)
    assert T==(M+1)*x*P and T<0
    print('prefix extremal length, quartic negative',P,'quintic negative',T)
def check_w(m,x,W):
    assert len(W)<=6 and min(W.values())>=0
    for j in range(6):
        assert sum(comb(i,j)*w for i,w in W.items())==comb(m,j)*x**j
def bridges():
    # The Voronoi intervals below are continuous in mu=M*x. Endpoints scaled by 2.
    for M in (300001,500000,10**6,10**7,10**8):
        m=M+1;G=D.path(M,16);S=D.universal(m);F=set(S)
        assert 0 in F and m in F and set(G)<=F and all(k in F and m-k in F for k in range(23873))
        for i,j in zip(G,G[1:]):
            step=j-i;assert step>0 and (step==1 or M*(step+16)**2<=3*i*(M-i))
            assert 3*i*(M-i)<M*(step+17)**2
        count=0
        def h2(t):return 3*t*(2*M-t) # scaled by 4M
        for b,i in enumerate(G):
            l=max(0,G[b-1]+i-1) if b else 0
            r=min(2*M,i+G[b+1]-1) if b<len(G)-1 else 2*M
            limit=4*M*256**2
            top=h2(min(r,max(l,M)))
            if top<limit:continue
            low=max(limit,min(h2(l),h2(r)))
            assert 2<=b<len(G)-2
            # Both targets mu and mu+1 are covered by the SAME five original indices.
            assert max(abs(t-2*i+d) for t in (l,r) for d in (0,2))**2*4*M<=low
            for a in range(b-2,b+2):
                d=G[a+1]-G[a]
                assert 4*M*(d+12)**2<=low and top<=4*M*(d+21)**2
            count+=1
        ends=[]
        for x in (Q(1,3),Q(1,2),Q(3,4)):
            T,z,e,W=D.bulk(m,x)
            assert set(W)<=F and z==L.val(m,T,1,x)
            check_w(m,x,W);ends.append(e)
        print('M / purchased / intersecting cells / signs as endpoints',M,len(S),count,ends)
def decoding():
    data=json.loads((home/'small.json').read_bytes())
    for r in data:
        m=r['m'];S=r['opt']
        for j in range(1,32):
            x=Q(j,32)
            for W in (D.fan(m,x,S)[0], D.univariate(m,x,S)):check_w(m,x,W)
    G={int(m):S for m,S in json.loads((home/'finite.json').read_bytes()).items()}
    assert len(G[100000])==600
    C=D.path(100000,2)
    assert set(G[100000])==set(C)|{99940,0,1,2,3,4,99996,99997,99998,99999,100000}
    for m in (4096,100000):
        for x in (Q(1,2),Q(1,3),Q(3539,4096),Q(1999,2000)):
            W,cost=D.fan(m,x,G[m]);check_w(m,x,W)
            assert set(W)<=set(G[m])
            if x==Q(1,2):print('centroid search',m,cost,sorted(W))
    A={r['m']:len(r['opt']) for r in data}
    rows=list(csv.reader((home/'bounds.csv').read_text().splitlines()))[1:]
    assert len(rows)==60
    for k,row in enumerate(rows,5):
        q,N,lo,hi=map(int,row);n=q+5
        assert (q,N)==(k,(n+1)**2)
        a=sum(A[j] if j<=22 else D.lower4(j-1)+1 for j in range(6,n+1))
        b=sum(A[j] if j<=22 else len(G[j]) for j in range(6,n+1))
        assert lo==42-2*n+2*a-2*(q==5)
        assert hi==(108 if q==5 else 41-n+2*b)
    print('square intervals 5..64 PASS',rows[-1])
if __name__=='__main__':
    assert __debug__
    references();incompatible_lift();tail();Prefix64.run();C.run();bridges()
    L.small();L.examples();L.finite();decoding();B.run()
    print('PASS 64')
