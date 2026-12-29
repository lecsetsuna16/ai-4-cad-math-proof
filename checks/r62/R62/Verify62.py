"""Independent finite checks. Uses only the standard library. No LP, generator or prior directory."""
from fractions import Fraction as Q
from itertools import combinations,product
from math import comb,lcm
from functools import lru_cache
from pathlib import Path
import json,csv
home=Path(__file__).resolve().parent
def load(name):return json.loads((home/(name+'.json')).read_bytes())
def quad(A,B,C):
    # min on [0,1] via endpoints and the interior stationary point
    if C<0 or A+B+C<0:return False
    return not(A>0 and -2*A<B<0 and 4*A*C<B*B)
@lru_cache(None)
def cubic(m,a,b,c,s):
    # Signed polynomial s (T-a)(T-b)(T-c), directly averaged using ordinary moments.
    c0=-s*a*b*c
    c1=s*m*(a*b+a*c+b*c-a-b-c+1)
    c2=s*m*(m-1)*(3-a-b-c)
    c3=s*m*(m-1)*(m-2)
    if c0==0:return quad(c3,c2,c1)
    assert c0+c1+c2+c3==0
    return quad(-c3,c0+c1,c0)
def facets(m,S):
    if len(S)<4 or S[0]!=0 or S[-1]!=m:return False
    for a,b,c in combinations(S,3):
        values=[(k-a)*(k-b)*(k-c) for k in S]
        if min(values)>=0 and not cubic(m,a,b,c,1):return False
        if max(values)<=0 and not cubic(m,a,b,c,-1):return False
    return True
def edge(M,i,j):
    # test the quadratic by minimising the polynomial BEFORE completing the square
    return quad(M*(M-1),M*(1-i-j),i*j)
def allowed(m,a,b):
    if a==0:return b==1
    if b==m:return a==m-1
    return edge(m-1,a,b) and edge(m-1,a-1,b-1)
def chains():
    total=0;surv=0
    for m in range(3,14):
        minimum=m+1;num=0
        for mask in range(1<<(m+1)):
            S=tuple(i for i in range(m+1) if mask>>i&1)
            ok=facets(m,S)
            test=(len(S)>=4 and S[0]==0 and S[-1]==m and all(allowed(m,i,j) for i,j in zip(S,S[1:])))
            assert ok==test
            total+=1;surv+=ok
            if ok:
                if len(S)<minimum:minimum=len(S);num=0
                if len(S)==minimum:num+=1
        print('m',m,'exact optimum',minimum,'min supports',num)
        assert minimum==len(load('chains')[str(m)]['opt'])
    print('all subset checks',total,'feasible',surv)
    from Chain62 import chain,jump,overlap
    for M in range(2,257):
        for i in range(M):
            t=jump(M,i)
            assert i<t<=M and edge(M,i,t) and (t==M or not edge(M,i,t+1))
    for m in range(3,101):
        v=chain(m);w=overlap(m);G=[1]
        for j in range(1,m+1):
            G.append(min(G[k]+1 for k in range(j) if allowed(m,k,j)))
        assert all(allowed(m,i,j) for z in (v,w) for i,j in zip(z,z[1:]))
        assert len(v)==G[-1] and len(chain(m-1,2))+1<=len(v)<=len(w)<=len(chain(m-1,2))+2
        if m>=4:
            for r in range(1,m):assert allowed(m,r-1,r+1)==(3<=r<=m-3)
        if m<=64:
            saved=load('chains')[str(m)]
            assert saved==dict(opt=list(v),quadratic=list(chain(m-1,2)),splice=list(w))
    assert not facets(5,(0,1,3,4,5)) and not facets(5,(0,1,2,4,5))
    assert facets(6,(0,1,2,4,5,6))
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
    n=q+3;D,h=rows(3,q);E,_=rows(q,3)
    for k,r in enumerate(D):
        i,j=divmod(k,n+1)
        assert r==D[-k-1][::-1]
        assert all(r[a*(q+1)+b]==E[j*(n+1)+i][b*4+a] for a,b in product(range(4),range(q+1)))
        if j>=q:continue
        for a in range(4):
            v=sum(x*binom(t//(q+1),a)*binom(t%(q+1),j) for t,x in enumerate(r))
            assert Q(v,h*comb(3,a)*comb(q,j))==Q(binom(min(i,n-j),a),comb(n,j)*comb(n-j,a))
    # Test pair relation for deleting the entire internal diagonal.
    for i in range(n):
        d=i*(n+1)+n-i
        assert all(x+y==z+w for x,y,z,w in zip(D[d],D[d+n],D[d-1],D[d+n+1]))
def bern(n,x):return [comb(n,i)*x**i*(1-x)**(n-i) for i in range(n+1)]
def evaluate(q,u,v):return [x*y for x,y in product(bern(3,u),bern(q,v))]
def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))
def check_upper(q,D,h):
    W=load('cover'+str(q));n=q+3;S=set(W['S']);assert W['q']==q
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
        assert 0<=u<=1 and 0<=v<=1 and len(X)==(q+1)*4
        K={i for i,r in enumerate(D) if abs(dot(r,X))>h}
        assert K and K==set(H) and not seen&K and len(K&S)==1
        margins.append(dot(evaluate(q,u,v),X)-1)
        seen|=K;single+=len(K)==1
    assert min(margins)>0 and len(W)==len(S)
    n=q+3
    singles={(0,j) for j in range(n+1) if q!=3 or j!=3}
    singles|={(1,n-2),(1,n-3),(2,n-3)}
    singles|={(i,n-m) for m in range(4,n+1) for i in (1,2,m-2,m-1)}
    singles|={(n-i,n-j) for i,j in singles}
    assert single==len(singles)==10*q+12-2*(q==3)
    assert {G[0] for _,_,_,G in W if len(G)==1}=={(n+1)*i+j for i,j in singles}
    print(q,'disjoint groups',len(W),'singleton groups',single,'min excess',min(margins))
def query(q,D,h,S):
    from Decode62 import select,weights,estimate
    for mode in ['general','short']:
        K=select(q,mode)
        if mode=='short':assert S==set(K)
        for x,y in [(Q(0),Q(1)),(Q(1,3),Q(2,3)),(Q(1,3),Q(1,6)),(Q(7,8),Q(3,7))]:
            t=weights(q,x,y,mode)
            assert set(t)==set(K) and min(t.values())>=0 and sum(t.values())==1
            assert [sum(w*D[i][j] for i,w in t.items())/h for j in range(4*(q+1))]==evaluate(q,x,y)
            assert estimate(q,x,y,[Q(7,10)]*len(K),mode)==Q(7,10)
def main():
    assert __debug__
    d=load('audit61')
    assert [x['n'] for x in d['counts']]==[20,28,36,46,56,66]
    assert '254' in d['printed'] and sum(x['n'] for x in d['counts'])==252
    print('README count 254 -> 252')
    chains()
    from Chain62 import layer_bounds
    for q in range(3,13):check_layers(q)
    for q in range(3,8):
        D,h=rows(3,q)
        S=check_upper(q,D,h);opposition(q,D,h,S);query(q,D,h,S)
        if q==3:
            assert set(range(49))-S=={3,12,18,21,24,27,30,36,45}
            x,y,z,K=next(d for d in load('witness3') if d[-1]==[16])
            z=list(map(Q,z))
            assert (Q(x),Q(y))==(Q(3,4),Q(1,64))
            assert dot(z,D[16])/h==Q(76,75)
            assert dot(z,evaluate(q,Q(x),Q(y)))==Q(163841,163840)
            print('16-only omission: all others <=1, at target 163841/163840')
        assert len(S)==layer_bounds(q)[0]
    for r in csv.DictReader((home/'counts.csv').read_text().splitlines()):
        assert (int(r['lower']),int(r['upper']))==layer_bounds(int(r['q']))
    print('PASS 62')
if __name__=='__main__':main()
