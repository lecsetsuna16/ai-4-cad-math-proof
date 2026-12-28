"""Proof-producing oracle. Reads only compiled public laws, threshold and paid prefixes."""
from Surface49 import *
from heapq import heappush,heappop
from math import isqrt
def upper(p,c):
    return max(F(sum(max(abs(p[2*j]+c[j]*w),abs(p[2*j+1]+c[j]*w))**2
                     for j in range(3)),w*w) for w in p[6:8])
def lower(p,c):
    s=F(0)
    for j,x in enumerate(c):
        a,b=p[2*j:2*j+2]
        lo=x+F(a,p[7] if a>=0 else p[6])
        hi=x+F(b,p[6] if b>=0 else p[7])
        s+=max(F(0),lo,-hi)**2
    return s
def micro(s,up=False):
    n=isqrt(s.numerator*10**12//s.denominator)
    return F(n+int(up and n*n*s.denominator!=s.numerator*10**12),10**6)
def join(a,b):return [(i+j) for i,j in zip(a,b)]
def center(H,mn):
    m,n=mn
    w=[comb(m-1,i)*comb(n-1,j) for i in range(m) for j in range(n)]
    return tuple(sum(a*b for a,b in zip(w,x)) for x in zip(*H))
def samples(B,H,mn):
    m,n=mn;a,b,c,d=B
    return list(zip(corners(B),[H[0],H[n-1],H[-n],H[-1]]))+[(((a+b)/2,(c+d)/2),center(H,mn))]

def contact(g,tau,trim):
    # General centered quadratic gap. An optional exact terminal at a conic tangency.
    if g['prefix'] or g['deg']!=[2,2] or g['knots']!=g['refKnots'] or g['deg']!=g['refDeg'] or len(g['ref'])!=9:return
    z=list(map(vec,g['terms']['0']));ref=homogeneous(g['ref'])
    if not all(x[3]==y[3] and x[:2]==y[:2] and x[2]>=y[2] for x,y in zip(z,ref)):return
    H=[tau*x[3]-x[2]+y[2] for x,y in zip(z,ref)]
    if H!=H[::-1] or H[0:3]!=H[6:9]:return
    if any(H[i]!=H[i+2] for i in [0,3,6]):return
    def gap(i,j):
        z=[[1,2,1],[4,0,0]]
        return sum(x*y*v for (x,y),v in zip(product(z[i],z[j]),H))/16
    A=gap(0,0);B=4*(gap(1,0)-A);C=4*(gap(0,1)-A);D=16*(gap(1,1)-A)-(B+C)*4
    for x,y,r,s in trim.E:
        if x!=F(1,2) or y!=x or r!=s:continue
        t=r*r
        if C>=0 and A+C*t>=0 and min(B-C,B-C+D*t)>=0 and all(
          A+B*u+C*v+D*u*v>=0 for u,v in product([F(0),F(1,4)],[t,F(1,4)])):
            return dict(verdict='pass',upper=tau,method='contact',gap=[A,B,C,D],radius=r)

class Engine:
    def __init__(self,g):
        self.g=g
        self.blocks,self.mn,self.c,self.tab=prepare(g)
        self.cache={};self.calls=0;self.nodes=0
    def hull(self,pref):
        k=tuple(pref)
        if k not in self.cache:self.cache[k]=[envelope(t,k) for t in self.tab]
        return self.cache[k]
    def proof(self,pref,flag,tau,depth=9,cap=1600,exact=True):
        assert len(pref)==len(self.g['prefix']) and all(a.startswith(b) for a,b in zip(pref,self.g['prefix']))
        trim=Trim(self.g,flag);tau=F(tau);T=tau*tau;mn=self.mn;c=self.c
        self.calls+=1
        if exact:
            alg=contact(self.g,tau,trim)
            if alg:return alg
        queue=[];leaf={};best=F(-1);qbest=None;seen=0;hi=F(0)
        def add(i,path,B,H):
            nonlocal hi,best,qbest,seen
            seen+=1
            key=str(i)+'/'+path
            why=trim.out(B)
            if why:
                leaf[key]=why;return
            a=max(upper(h,c) for h in H)
            for q,h in samples(B,H,mn):
                y=lower(h,c)
                if y>best and trim.keep(q):best=y;qbest=q
            if a<=T:
                leaf[key]='p';hi=max(hi,a);return
            heappush(queue,(-a,i,path,B,H))
        for i,(B,H) in enumerate(zip(self.blocks,self.hull(pref))):add(i,'',B,H)
        while queue and best<=T:
            if len(queue[0][2])>=depth or seen>=cap:break
            _,i,path,B,H=heappop(queue)
            for j,(box,z) in enumerate(zip(boxes(B),split(H,mn))):add(i,path+str(j),box,z)
        self.nodes+=seen
        if best>T:
            return dict(verdict='reject',method='point',uv=qbest,lower=micro(best),lo2=best)
        if not queue:
            return dict(verdict='pass',method='cover',leaves=leaf,upper=micro(hi,True),hi2=hi)
        a,i,path,B,H=queue[0]
        return dict(verdict='unknown',method='limit',box=B,upper=micro(max(hi,-a),True),
                    lower=micro(max(best,F(0))),uv=qbest,reason='uncovered_or_mixed')

def gradient(H,mn,c):
    # Fixed net. Sign of the squared-distance derivative in at least one direction.
    m,n=mn
    assert all(a[0::2]==a[1::2] for a in H)
    A=[tuple(a[2*j]+c[j]*a[6] for j in range(3))+(a[6],) for a in H]
    def bounds(Z):return [(min(z),max(z)) for z in zip(*Z)]
    def times(x,y):
        t=[a*b for a,b in product(x,y)];return min(t),max(t)
    vals=bounds(A)
    for step in (n,1):
        diff=bounds([tuple(x-y for x,y in zip(A[k+step],A[k]))
            for k in range(m*n-step) if step!=1 or k%n!=n-1])
        lo=hi=0
        for i in (0,1,2):
            a,b=times(diff[i],vals[3]);p,q=times(vals[i],diff[3])
            v,w=times((a-q,b-p),vals[i]);lo+=v;hi+=w
        if lo>0 or hi<0:return ('u' if step==n else 'v')+('+' if lo>0 else '-')
    return ''
def touch(E,B):
    x,y,r,t=E;a,b,c,d=B
    return (bd((min(max(a,x),b),min(max(c,y),d)),E)<=0 and max(bd(q,E) for q in corners(B))>=0)
def boundary(g,H,mn,c,blocks,cut,which,anchor,maxdepth=12):
    # Offline proof on exact smooth clamped charts: M must lie on selected trim.
    q,lo2=anchor;T=Trim(g,cut)
    L={};remaining=[]
    def step(i,key,B,A):
        name=str(i)+'/'+key
        why=T.out(B)
        if why:L[name]=why;return
        if max(upper(a,c) for a in A)<lo2:L[name]='p';return
        sign=gradient(A,mn,c)
        edges_clear=all(min(line(x,y,z) for z in corners(B))>0 for x,y in T.H)
        if sign and edges_clear and all(j==which or not touch(e,B) for j,e in enumerate(T.E)):
            L[name]=sign;return
        if len(key)==maxdepth:remaining.append(B);return
        for j,(b,h) in enumerate(zip(boxes(B),split(A,mn))):step(i,key+str(j),b,h)
    for i,B in enumerate(blocks):step(i,'',B,H[i])
    return dict(ellipse=which,uv=q,lo2=lo2,leaves=L,unresolved=remaining)
