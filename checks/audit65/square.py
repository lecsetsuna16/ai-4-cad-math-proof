"""Exact R65 checks using symmetric multiaffine products, without the original solver."""
import sys,json
from fractions import Fraction as Q
from pathlib import Path
from math import comb,lcm,isqrt,pi,log,sqrt
from itertools import combinations,product
from functools import lru_cache
if not __debug__: raise RuntimeError("Do not disable assertions")
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'data'
def read(file):return json.loads((root/(file+'.json')).read_bytes())
def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))

# Each factor contributes either one u-slot or one v-slot. Keep exactly six u-slots.
# t^6 z^a w^b in product [(1-v)+vw + t((1-u)+uz)] is the required polar form,
# after division by C(n,6). The DP maintains integer numerators at every stage.
def polar(nodes):
    q=len(nodes)-6
    A={(0,0,0):1}
    scale=comb(len(nodes),6)
    for u,v in nodes:
        d=lcm(u.denominator,v.denominator);x=int(u*d);y=int(v*d);scale*=d
        B={}
        for (r,a,b),t in A.items():
            for dr,da,db,c in ((0,0,0,d-y),(0,0,1,y),(1,0,0,d-x),(1,1,0,x)):
                if not c or r+dr>6 or b+db>q:continue
                key=(r+dr,a+da,b+db)
                B[key]=B.get(key,0)+t*c
        A=B
    row=tuple(A.get((6,a,b),0) for a,b in product(range(7),range(q+1)))
    assert sum(row)==scale and min(row)>=0
    return row,scale
@lru_cache(None)
def catalog(q):
    n=q+6
    D=[]
    for i,j in product(range(n+1),repeat=2):
        V=[(int(k<i),int(k>=n-j)) for k in range(n)]
        row,h=polar(V);assert h==comb(n,6)
        D.append(row)
    assert len(D)==len(set(D))
    return D,h
def field(q,u,v,X):
    def evaluate(A,t):
        while len(A)>1:A=[a*(1-t)+b*t for a,b in zip(A,A[1:])]
        return A[0]
    assert len(X)==7*(q+1)
    return evaluate([evaluate(X[i:i+q+1],v) for i in range(0,len(X),q+1)],u)
def net(file,expect,cap=Q(1)):
    obj=read(file);q=obj['q'];n=q+6
    D,h=catalog(q)
    S=frozenset(obj['S'])
    assert obj["q"]==6 and len(S)==expect==len(obj['S']) and min(S)>=0 and max(S)<len(D)
    count=0;gain=Q(0)
    def walk(T,N):
        nonlocal count,gain
        if isinstance(N,list):
            assert len(N) in (4,5)
            i,j=N[:2];assert 0<=i<j<3
            t=Q(N[4]) if len(N)==5 else Q(1,2)
            assert 0<t<1
            V=tuple(a+(b-a)*t for a,b in zip(T[i],T[j]))
            return sum(walk([V if a==k else z for a,z in enumerate(T)],sub) for k,sub in zip((i,j),N[2:4]))
        rows=N['weights']
        assert len(rows)==comb(n+2,2)
        for (a,b),w in zip(((a,b) for a in range(n+1) for b in range(n+1-a)),rows,strict=True):
            assert w and all(k in S for k,_ in w) and len(set(k for k,_ in w))==len(w)
            coeff=[Q(val) for k,val in w]
            assert sum(coeff)==1
            gain=max(gain,sum(map(abs,coeff)))
            assert gain<=cap
            den=lcm(*(v.denominator for v in coeff))
            W=[int(z*den) for z in coeff]
            X,d=polar([T[0]]*a+[T[1]]*b+[T[2]]*(n-a-b))
            # exact comparison to the sparse combination on the parent table
            cols=zip(*(D[k] for k,val in w))
            assert all(x*h*den==d*dot(W,col) for x,col in zip(X,cols,strict=True))
            count+=1
        (x,y),(z,w),(r,s)=T
        return abs((z-x)*(s-y)-(r-x)*(w-y))
    G=obj['trees']
    assert len(G)==2
    for side,tree in enumerate(G):
        T=[(1-side,side),(side,1-side),(side,side)]
        assert walk(T,tree)==1
    print(file,'| selected',len(S),'| polar identities',count,'| gain',gain)
    return S,count

def check(q,cost):
    S,num=net('cover'+str(q),cost)
    D,h=catalog(q);groups=[];covered=set();gap=[]
    for x,y,v,ids in read('witness'+str(q)):
        a,b=Q(x),Q(y);X=list(map(Q,v))
        assert 0<=a<=1 and 0<=b<=1
        t=field(q,a,b,X)
        assert t>1
        J={k for k,r in enumerate(D) if abs(dot(r,X))>h}
        assert J and J==set(ids) and J.isdisjoint(covered) and len(J&S)==1
        groups.append(J);gap.append(t-1);covered.update(J)
        if J=={14}:assert (a,b,t,dot(D[14],X)/h)==(Q(1,20),Q(1,160),Q(128003,128000),Q(661,660))
    assert len(groups)==cost
    single=sum(len(g)==1 for g in groups)
    assert single==154 and covered==S
    assert set(range(169))-S=={6,78,90,162}|set(range(24,145,12))
    print('disjoint groups',cost,'singletons',single,'excess',min(gap))
    return num
def layer(q):
    n=q+6;D,h=catalog(q);z=0
    for j in range(q):
        m=n-j
        for i in range(n+1):
            row=D[i*(n+1)+j]
            for a in range(7):
                v=sum(t*comb(k%(q+1),j)*comb(k//(q+1),a) for k,t in enumerate(row))
                assert v*comb(m,a)*comb(n,j)==h*comb(q,j)*comb(6,a)*comb(min(i,m),a)
                z+=1
    for i in range(n):
        k=i*(n+1)+n-i
        assert all(a+b==c+d for a,b,c,d in zip(D[k],D[k+n],D[k-1],D[k+n+1]))
    return z

if __name__=='__main__':
    assert check(6,154)==4368
    print("layer moments",sum(layer(q) for q in range(6,21)),"diagonal checks q=6..20")
