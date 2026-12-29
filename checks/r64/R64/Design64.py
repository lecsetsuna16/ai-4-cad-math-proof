"""Two schedules on one support. The universal version is independent of data files."""
from math import isqrt,comb,prod
from fractions import Fraction as Q
from pathlib import Path
from itertools import combinations
from bisect import bisect_left,bisect_right
import json,sys
home=Path(__file__).resolve().parent
def lower4(m,seq=False):
    if m<=7:return m+1
    a=3;S=[a]
    while a<m-3:
        b=3*(m-2*a)
        d=(b+isqrt(b*b+(m+3)*(12*a*(m-a)+6*m)))//(m+3)
        a=min(m-3,a+d)
        S.append(a)
    return S if seq else 6+2*(len(S)-1)
def path(m,shrink):
    # floor(sqrt(3 V_i))-shrink with V_i=i(1-i/m)
    g=[0]
    while g[-1]<m:
        i=g[-1];g.append(min(m,i+max(1,isqrt(3*i*(m-i)//m)-shrink)))
    return g

def universal(m,L=23871):
    M=m-1
    if M<=300000:return list(range(m+1))
    assert L>=23871
    D=range(min(m+1,L+2))
    return sorted(set(path(M,16))|set(D)|{m-i for i in D})
def window(S,k,w):
    a=max(0,min(k+1-w,len(S)-2*w))
    return S[a:a+2*w]
def quintics(S):
    for C,t in ((S[1:],1),(S[:-1],-1)):
        R=S[0] if t==1 else S[-1]
        for i in range(len(C)-1):
            for j in range(i+2,len(C)-1):yield (R,C[i],C[i+1],C[j],C[j+1]),t
def bern5(A,a,b,m):
    z=[(b-a)**j*sum(A[i]*comb(i,j)*a**(i-j)*m**(5-i) for i in range(j,6)) for j in range(6)]
    return [sum(z[j]*comb(i,j)*(10//comb(5,j)) for j in range(i+1)) for i in range(6)]
def pass5(Z,budget=10):
    if min(Z)>=0:return True
    if not budget or Z[0]<0 or Z[5]<0:return False
    L=[sum(comb(i,j)*Z[j] for j in range(i+1))<<(5-i) for i in range(6)]
    R=[sum(comb(5-i,j)*Z[i+j] for j in range(6-i))<<i for i in range(6)]
    return pass5(L,budget-1) and pass5(R,budget-1)
def failure(m,G,w):
    from Layer64 import power
    cache={}
    for k,(a,b) in reversed(list(enumerate(zip(G,G[1:])))):
        Z=sorted({0,m,*window(G,k,w)})
        for R,s in quintics(Z):
            if (R,s) not in cache:cache[R,s]=power(m,R,s)
            if not pass5(bern5(cache[R,s],a,b,m)):return R,s
    return None
def trial(m,c,w):
    G=sorted(set(path(m,c))|set(range(5))|set(range(m-4,m+1)))
    F=failure(m,G,w)
    if F is None:return G
    if m>69:
        (_,a,b,u,v),s=F
        i,j=max([(a,b),(u,v)],key=lambda t:t[1]-t[0])
        z=(i+j)//2
        if z not in G:
            Y=sorted(G+[z])
            if failure(m,Y,w) is None:return Y
    return None
def compact(m):
    for c in ((0,1,2,3,4) if m<=69 else (2,3,4)):
        T=trial(m,c,6 if m<=69 else 5)
        if T:return T
    return None
def select(m):
    if m<5:return list(range(m+1))
    if m<=22:return json.loads((home/'small.json').read_bytes())[m-5]['opt']
    if m>100000:return universal(m)
    return compact(m) or universal(m)
def moment(m,x,R):
    from Layer64 import power
    return sum(z*x**i for i,z in enumerate(power(m,R)))
def lag(m,x,T):
    W={}
    for i in T:
        R=[a for a in T if a!=i]
        W[i]=moment(m,x,R)/prod(i-a for a in R)
    assert sum(W.values())==1
    if min(W.values())>=0:return W
def bulk(m,x):
    # Build the common interior stencil on the degree M=m-1 grid.
    x=Q(x);M=m-1;mu=M*x
    assert M>300000 and 3*mu*(1-x)>=256**2
    g=path(M,16)
    k=bisect_right(g,mu+Q(1,2))-1
    r=min((k,k+1),key=lambda i:abs(g[i]-mu-Q(1,2)))
    T=g[r-2:r+3]
    assert len(T)==5 and 0<T[0] and T[-1]<m
    z=moment(m,x,T);e=m if z>=0 else 0
    result=lag(m,x,T+[e])
    assert result is not None
    return T,z,e,result
def fan(m,x,S):
    # Fan from 0. Only two candidates for the second adjacent pair per first pair.
    # S is sorted, includes 0,m. For speed reflect towards the nearer endpoint.
    x=Q(x);N=len(S)
    if x>Q(1,2):
        ans,stats=fan(m,1-x,[m-i for i in reversed(S)])
        return {m-i:z for i,z in ans.items()},stats
    nu=1+(m-2)*x;V=(m-2)*x*(1-x)
    tests=0
    for i in range(1,N-4):
        a,b=S[i],S[i+1]
        D=V+(nu-a)*(nu-b)
        if D<0:raise ValueError('negative weighted moment')
        if D==0:indices=[i+2]
        else:
            r=nu+V*(2*nu-a-b+1-2*x)/D
            indices=sorted({bisect_left(S,r)-1,bisect_right(S,r)-1})
        for j in indices:
            if not i+2<=j<=N-3:continue
            tests+=1
            W=lag(m,x,[0,a,b,S[j],S[j+1],m])
            if W is not None:return W,(i,tests)
    raise ValueError('support insufficient for this query')
def univariate(m,x,S):
    x=Q(x);assert 0<=x<=1 and S[0]==0 and S[-1]==m
    if x==0 or x==1:return {int(m*x):Q(1)}
    if m<=5:return {i:comb(m,i)*x**i*(1-x)**(m-i) for i in range(m+1)}
    if m>300001 and 3*(m-1)*x*(1-x)>=256**2:
        W=bulk(m,x)[-1]
        if set(W)<=set(S):return W
    k=bisect_right(S,m*x)-1
    i=max(1,min(len(S)-6,k-2))
    Z=S[i:i+5]
    e=m if moment(m,x,Z)>=0 else 0
    W=lag(m,x,Z+[e])
    if W is not None:return W
    return fan(m,x,S)[0]
def schedules(q,fast=True):
    n=q+5;assert q>=5
    C=[(select if fast else universal)(m) for m in range(n+1)]
    base={(n+1)*i+n-m for m,G in enumerate(C) for i in G}
    return C,sorted(base|{(n+1)**2-1-k for k in base})
def two(q,C,u,v):
    n=q+5;u=Q(u);v=Q(v)
    assert 0<=u<=1 and 0<=v<=1
    rev=u+v>1
    if rev:u,v=1-u,1-v
    X=u/(1-v) if v!=1 else Q(0)
    W={}
    for m,S in enumerate(C):
        g=comb(n,m)*v**(n-m)*(1-v)**m
        if not g:continue
        for i,t in univariate(m,X,S).items():
            k=(n+1)*i+n-m
            W[(n+1)**2-1-k if rev else k]=g*t
    assert min(W.values())>=0 and sum(W.values())==1
    return W
def short_ids():
    return json.loads((home/'cover5.json').read_bytes())['S']
def short(u,v):
    n=10;u=Q(u);v=Q(v)
    assert 0<=u<=1 and 0<=v<=1
    rev=u+v>1
    if rev:u,v=1-u,1-v
    obj=json.loads((home/'cover5.json').read_bytes())
    node=obj['trees'][int(rev)];p=[u,v,1-u-v]
    while type(node)==list:
        a,b=node[:2];r=Q(node[4]) if len(node)==5 else Q(1,2)
        if p[b]*(1-r)>=p[a]*r:
            p[a]/=(1-r);p[b]-=p[a]*r;node=node[2]
        else:
            p[b]/=r;p[a]-=p[b]*(1-r);node=node[3]
    W=dict.fromkeys(obj['S'],Q(0));rows=iter(node['weights'])
    for i in range(11):
        for j in range(11-i):
            f=comb(10,i)*comb(10-i,j)*p[0]**i*p[1]**j*p[2]**(10-i-j)
            for k,y in next(rows):W[k]+=f*Q(y)
    assert min(W.values())>=0 and sum(W.values())==1
    return W
def bounds(finite):
    opt=json.loads((home/'small.json').read_bytes())
    L=[1,2,3,4,5]+[len(r['opt']) for r in opt]
    U=L[:]
    for m in range(23,70):
        L.append(lower4(m-1)+1);U.append(len(finite[m]))
    rows=[]
    for q in range(5,65):
        n=q+5
        lo=2*(n+1)-2*(q==5)+20+2*sum(r-2 for r in L[6:n+1])
        hi=2*sum(U[:n+1])-n-1
        if q==5:hi=108
        rows.append((q,(n+1)**2,lo,hi))
    return rows
if __name__=='__main__':
    if len(sys.argv)==3:
        print('selected',short_ids())
        print('at query',{k:str(x) for k,x in short(*sys.argv[1:]).items() if x})
    else:
        obj={}
        for m in (*range(23,70),100,128,256,512,1000,4096,10000,100000):
            G=compact(m)
            if not G:
                print('not certified',m);continue
            obj[m]=G
            if m>69:print(m,lower4(m-1)+1,len(G))
        (home/'finite.json').write_text(json.dumps(obj,separators=(',',':')),encoding='ascii')
        out=bounds(obj)
        print([r for r in out if r[0] in (5,6,7,8,12,16,17,32,64)])
        (home/'bounds.csv').write_bytes(('q,full,lower,upper\n'+''.join('%d,%d,%d,%d\n'%r for r in out)).encode())
