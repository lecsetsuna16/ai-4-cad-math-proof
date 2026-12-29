"""Fixed schedules. The universal one does not need the small optimisation files."""
from math import isqrt,comb,prod
from fractions import Fraction as Q
from pathlib import Path
from itertools import combinations
from bisect import bisect_right
import json,sys
home=Path(__file__).resolve().parent
def lower(m,seq=False):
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
def tight(m,a,b,direction=1):
    t=[a]
    while t[-1]!=b:
        i=t[-1];d=max(1,isqrt(i*(m-i)//(4*m)))
        t.append(i+direction*min(d,abs(i-b)))
    return t
def universal(m):
    if m<=300000:return tight(m,0,m)
    g=path(m,16)
    l=next(k for k in g if k>=100000)
    r=next(k for k in reversed(g) if k<=m-100000)
    assert l<r
    return sorted(set(g)|set(tight(m,0,l))|set(tight(m,m,r,-1)))
def window(G,i,w=4):
    k=max(0,min(i+1-w,len(G)-2*w));return G[k:k+2*w]
def trial(m,c,w):
    # A conditional proposal, accepted only if every interval is certified.
    from Small63 import power,layer,tobern,locate
    G=sorted(set(path(m,c))|{0,1,2,3,m-3,m-2,m-1,m})
    for i,(a,b) in enumerate(zip(G,G[1:])):
        for R,s in layer(m,window(G,i,w)):
            try:e=locate(tobern(power(m,R,s),a,b,m))
            except AssertionError:return None
            if e is not None:return None
    return G
def compact(m):
    if 21<=m<=68:
        for c in (0,1,2,3):
            t=trial(m,c,6)
            if t is not None:return t
        return None
    return trial(m,2,4)
def proposed(m):
    if m<4:return list(range(m+1))
    if m<=20:return json.loads((home/'small.json').read_bytes())[m-4]['opt']
    if m>100000:return universal(m)
    return compact(m) or universal(m)
def Lagrange(m,x,T):
    from Small63 import power
    w={}
    for i in T:
        R=[a for a in T if a!=i]
        w[i]=sum(z*x**j for j,z in enumerate(power(m,R)))/prod(i-a for a in R)
    assert sum(w.values())==1
    if min(w.values())>=0:return w
def locate_weights(m,x,G):
    x=Q(x);assert 0<=x<=1 and G[0]==0 and G[-1]==m
    if x==0 or x==1:return {int(m*x):Q(1)}
    if m<=4:return {i:comb(m,i)*x**i*(1-x)**(m-i) for i in range(m+1)}
    k=bisect_right(G,m*x)-1
    # First try the nearest five. If needed, cone the far facets from the first vertex.
    b=min((k,k+1),key=lambda j:abs(m*x-G[j]));a=max(0,min(b-2,len(G)-5))
    r=Lagrange(m,x,G[a:a+5])
    if r is not None:return r
    w=4
    while True:
        S=window(G,k,w) if 2*w<len(G) else G
        for i,j in combinations(range(1,len(S)-1),2):
            if j==i+1:continue
            r=Lagrange(m,x,[S[0],S[i],S[i+1],S[j],S[j+1]])
            if r is not None:return r
        if S is G:break
        w=6 if w==4 else w*2
    raise ValueError('support insufficient for this query')
def schedules(q,fast=True):
    n=q+4;assert q>=4
    C=[(proposed if fast else universal)(m) for m in range(n+1)]
    base={(n+1)*i+n-m for m,G in enumerate(C) for i in G}
    return C,sorted(base|{(n+1)**2-1-k for k in base})
def two(q,C,u,v):
    n=q+4;u=Q(u);v=Q(v)
    assert 0<=u<=1 and 0<=v<=1
    rev=u+v>1
    if rev:u,v=1-u,1-v
    X=u/(1-v) if v!=1 else Q(0)
    W={}
    for m,S in enumerate(C):
        g=comb(n,m)*v**(n-m)*(1-v)**m
        if not g:continue
        for i,t in locate_weights(m,X,S).items():
            k=(n+1)*i+n-m
            W[(n+1)**2-1-k if rev else k]=g*t
    assert min(W.values())>=0 and sum(W.values())==1
    return W
def short_ids():
    return json.loads((home/'cover4.json').read_bytes())['S']
def short(u,v):
    n=8;u=Q(u);v=Q(v)
    assert 0<=u<=1 and 0<=v<=1
    rev=u+v>1
    if rev:u,v=1-u,1-v
    obj=json.loads((home/'cover4.json').read_bytes())
    node=obj['trees'][int(rev)];p=[u,v,1-u-v]
    while type(node)==list:
        a,b=node[:2];r=Q(node[4]) if len(node)==5 else Q(1,2)
        if p[b]*(1-r)>=p[a]*r:
            p[a]/=(1-r);p[b]-=p[a]*r;node=node[2]
        else:
            p[b]/=r;p[a]-=p[b]*(1-r);node=node[3]
    W=dict.fromkeys(obj['S'],Q(0));rows=iter(node['weights'])
    for i in range(9):
        for j in range(9-i):
            f=comb(8,i)*comb(8-i,j)*p[0]**i*p[1]**j*p[2]**(8-i-j)
            for k,y in next(rows):W[k]+=f*Q(y)
    assert min(W.values())>=0 and sum(W.values())==1
    return W
def costs(finite):
    opt=json.loads((home/'small.json').read_bytes())
    L=[1,2,3,4]+[len(r['opt']) for r in opt]
    U=L[:]
    for m in range(21,69):
        L.append(lower(m));U.append(len(finite[m]))
    rows=[]
    for q in range(4,65):
        n=q+4
        lo=2*(n+1)-2*(q==4)+12+2*sum(r-2 for r in L[5:n+1])
        hi=2*sum(U[:n+1])-(n+1)
        if q==4:hi=70
        rows.append((q,(n+1)**2,lo,hi))
    return rows
if __name__=='__main__':
    if len(sys.argv)==3:
        print('fixed selection',short_ids())
        print('nonzero weights',{k:str(x) for k,x in short(*sys.argv[1:]).items() if x})
    else:
        obj={}
        for m in (*range(21,69),100,128,256,512,1000,4096,10000,100000):
            G=compact(m);assert G
            obj[m]=G
            if m>68:print(m,len(G),'certified, universal',len(universal(m)))
        rows=costs(obj)
        (home/'bounds.csv').write_bytes(('q,full,lower,upper\n'+''.join('%d,%d,%d,%d\n'%r for r in rows)).encode())
        print([r for r in rows if r[0] in (4,5,6,8,16,32,64)])
        print('extra certified',sum(m<=68 for m in obj))
        (home/'finite.json').write_text(json.dumps(obj,separators=(',',':')),encoding='ascii')
