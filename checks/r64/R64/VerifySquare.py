"""Verify degree (5,5) by rebuilding triangular rows in area coordinates."""
from fractions import Fraction as Q
from pathlib import Path
from math import comb,lcm
from itertools import product
import json
home=Path(__file__).resolve().parent
def load(x):return json.loads((home/(x+'.json')).read_bytes())
def binom(n,k):return comb(n,k) if 0<=k<=n else 0
def rows(p,q):
    n=p+q;V={};h=comb(n,p)
    # Direct expansion of (1-u)=(1-u-v)+v and (1-v)=(1-u-v)+u.
    for i in range(n+1):
        for j in range(n+1-i):
            Z=[Q(comb(p,a)*comb(q,b)*binom(p-a,j-b)*binom(q-b,i-a),comb(n,i)*comb(n-i,j))
               for a in range(p+1) for b in range(q+1)]
            assert min(Z)>=0 and sum(Z)==1
            T=tuple(int(z*h) for z in Z);assert all(x*h==y for x,y in zip(Z,T))
            for k,fr in [(i*(n+1)+j,T),((n-i)*(n+1)+n-j,T[::-1])]:
                assert k not in V or V[k]==fr
                V[k]=fr
    assert len(V)==len(set(V.values()))==(n+1)**2
    return [V[i] for i in range(len(V))],h
def check_layers(q):
    n=q+5;D,h=rows(5,q);E,_=rows(q,5)
    for k,r in enumerate(D):
        i,j=divmod(k,n+1)
        assert r==D[-k-1][::-1]
        assert all(r[a*(q+1)+b]==E[j*(n+1)+i][b*6+a] for a,b in product(range(6),range(q+1)))
        if j>=q:continue
        for a in range(6):
            v=sum(x*binom(t//(q+1),a)*binom(t%(q+1),j) for t,x in enumerate(r))
            assert Q(v,h*comb(5,a)*comb(q,j))==Q(binom(min(i,n-j),a),comb(n,j)*comb(n-j,a))
    # Test pair relation for deleting the entire internal diagonal.
    for i in range(n):
        d=i*(n+1)+n-i
        assert all(x+y==z+w for x,y,z,w in zip(D[d],D[d+n],D[d-1],D[d+n+1]))
def bern(n,x):return [comb(n,i)*x**i*(1-x)**(n-i) for i in range(n+1)]
def evaluate(q,u,v):return [x*y for x,y in product(bern(5,u),bern(q,v))]
def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))
def check_upper(q,D,h):
    W=load('cover'+str(q));n=q+5;S=set(W['S']);assert W['q']==q
    assert len(S)==len(W['S']) and S<=set(range(len(D))) and len(W['trees'])==2
    I=[(i,j,n-i-j) for i in range(n+1) for j in range(n+1-i)]
    L=[[comb(n,i)*comb(n-i,j)*x**i*y**j*z**k for i,j,k in I] for x,y,z in I]
    leaves=depth=0
    def check(T,r,k):
        nonlocal leaves,depth
        if type(r)==list:
            assert len(r) in (4,5)
            a,b=r[:2];assert 0<=a<b<=2
            w=Q(r[4]) if len(r)==5 else Q(1,2)
            assert 0<w<1
            y=tuple(x+w*(v-x) for x,v in zip(T[a],T[b]))
            for i,z in zip((a,b),r[2:4]):
                P=T[:];P[i]=y;check(P,z,k+1)
            return
        leaves+=1;depth=max(depth,k);Y=[]
        assert len(r['weights'])==len(I)
        for R in r['weights']:
            id0=[i for i,z in R];v=[Q(z) for i,z in R]
            assert len(id0)==len(set(id0)) and set(id0)<=S and sum(v)==1 and min(v)>=0
            Y.append([dot(v,t)/h for t in zip(*(D[i] for i in id0))])
        d=lcm(*(v.denominator for t in Y for v in t))
        C=[[int(v*d) for v in col] for col in zip(*Y)]
        # Exact identity on N=(n+2 choose 2) unisolvent barycentric nodes.
        for w,v in zip(I,L):
            x,y=[dot(w,t)/n for t in zip(*T)]
            assert all(dot(c,v)*z.denominator==d*n**n*z.numerator for c,z in zip(C,evaluate(q,x,y),strict=True))
    for i,X in enumerate(W['trees']):
        a=Q(i);check([(1-a,a),(a,1-a),(a,a)],X,0)
    print(q,'selected',len(S),'leaves',leaves,'depth',depth,'identities',leaves*len(I))
    return S
def opposition(q,D,h,S):
    seen=set();W=load('witness'+str(q));single=0;margins=[]
    for a,b,x,H in W:
        u,v=Q(a),Q(b);X=list(map(Q,x))
        assert 0<=u<=1 and 0<=v<=1 and len(X)==(q+1)*6
        K={i for i,r in enumerate(D) if abs(dot(r,X))>h}
        assert K and K==set(H) and not seen&K and len(K&S)==1
        margins.append(dot(evaluate(q,u,v),X)-1)
        seen|=K;single+=len(K)==1
    assert min(margins)>0 and len(W)==len(S)

    assert len(W)==108==single
    print('forced',single,'smallest excess',min(margins))
def run():
    for q in range(5,13):check_layers(q)
    D,h=rows(5,5);S=check_upper(5,D,h)
    assert set(range(121))-S=={5,20,30,40,50,55,60,65,70,80,90,100,115}
    opposition(5,D,h,S)
    x,y,V,K=next(d for d in load('witness5') if d[-1]==[12])
    assert (Q(x),Q(y))==(Q(1,16),Q(1,128))
    assert dot(list(map(Q,V)),D[12])/h==Q(361,360)
    assert dot(list(map(Q,V)),evaluate(5,Q(x),Q(y)))==Q(65539,65536)
    print('id 12',x,y,dot(list(map(Q,V)),D[12])/h,dot(list(map(Q,V)),evaluate(5,Q(x),Q(y))))
    from Design64 import short,short_ids,schedules,two
    assert set(short_ids())==S
    for q in (5,7,12):
        D,h=rows(5,q)
        C,ids=schedules(q)
        for x,y in [(0,1),(0,0),(Q(1,3),Q(2,3)),(Q(7,8),Q(5,8)),(Q(1,16),Q(1,128)),(Q(1,3),Q(1,3))]:
            w=two(q,C,x,y)
            assert set(w)<=set(ids)
            for W in [w]+([short(x,y)] if q==5 else []):
                assert [sum(t*D[k][i] for k,t in W.items())/h for i in range(6*(q+1))]==evaluate(q,x,y)
    print('square PASS, q=5..12 clipped layers, both decoders')
if __name__=='__main__':run()
