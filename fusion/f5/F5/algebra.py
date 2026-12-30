"""Exact rational primitives. Increasing powers. Never infer an equality from a float."""
from fractions import Fraction as F
from math import comb,prod
from itertools import product
from pathlib import Path
import hashlib,json
O=F(1);Z=F(0)
def req(ok,why):
    if not ok:raise ValueError(why)
def enc(obj):return (json.dumps(obj,default=str,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def digest(obj):return hashlib.sha256(enc(obj)).hexdigest()
def read(p):return json.loads(Path(p).read_bytes(),parse_float=F)
def dump(path,x):
    with Path(path).open('xb')as f:f.write(enc(x))
def clean(a):
    a=list(a)
    while a and a[-1]==0:a.pop()
    return a
def add(a,b):
    m=[Z]*max(len(a),len(b))
    for j,v in enumerate(a):m[j]+=v
    for j,v in enumerate(b):m[j]+=v
    return clean(m)
def mul(a,b):
    m=[Z]*(len(a)+len(b))
    for i,p in enumerate(a):
        for j,q in enumerate(b):m[i+j]+=p*q
    return clean(m)
def scale(a,c):return clean([c*t for t in a])
def sub(a,b):return add(a,scale(b,-1))
def deriv(a):return clean([i*v for i,v in list(enumerate(a))[1:]])
def val(a,x):
    y=Z
    for t in reversed(a):y=y*x+t
    return y
def power(a,b):
    # Bernstein to monomial, degree len(a)-1. b is a common scalar.
    n=len(a)-1
    return clean([b*comb(n,j)*sum((-1)**(j-k)*comb(j,k)*a[k]for k in range(j+1))for j in range(n+1)])
def bern(a,n):
    assert len(a)<=n+1
    return [sum((F(comb(i,j),comb(n,j))*v for j,v in enumerate(a[:i+1])),Z)for i in range(n+1)]
def compose(a,l,h):
    b=[]
    for c in reversed(a):b=add([c],mul(b,[l,h-l]))
    return b
def split(C,t=O/2):
    A=[];B=[]
    while C:
        A.append(C[0]);B.append(C[-1])
        C=[tuple(u+t*(v-u)for u,v in zip(x,y))for x,y in zip(C,C[1:])]
    return A,B[::-1]
def restrict(C,a,b):
    if b<1:C=split(C,b)[0]
    return split(C,a/b)[1] if a else C
def cast(C,t):return split(C,t)[0][-1]
def un(H):return tuple(c/H[-1] for c in H[:-1])
def spans(p,t,n):
    req(type(p)==int and 0<=p<n and len(t)==n+p+1,'degree_or_knot_count')
    req(t==sorted(t) and t[p]<t[n] and all(t[i]<t[i+p+1] for i in range(len(t)-p-1)),'invalid_knots')
    return [(i,t[i],t[i+1])for i in range(p,n) if t[i]<t[i+1]]
def basis(p,t,n,span):
    # Global power coefficients on a specified nonempty open span.
    B={span:[O]}
    for k in range(1,p+1):
        D={}
        for i in range(span-k,span+1):
            u=t[i+k]-t[i];v=t[i+k+1]-t[i+1]
            a=mul(B.get(i,[]),[-t[i]/u,O/u])if u else []
            b=mul(B.get(i+1,[]),[t[i+k+1]/v,-O/v]) if v else []
            D[i]=add(a,b)
        B=D
    assert min(B)>=0 and max(B)<n
    return B
def sparse(a):
    return [[i,j,c]for (i,j),c in sorted(a.items())if c]
def restore(a):return {(i,j):F(c)for i,j,c in a}
def plus(*Ps):
    C={}
    for P in Ps:
        for ij,x in P.items():C[ij]=C.get(ij,Z)+x
    return {ij:c for ij,c in C.items()if c}
def times(P,c):return {ij:c*t for ij,t in P.items()if t*c}
def minus(P,Q):return plus(P,times(Q,-1))
def prod2(P,Q):
    A={}
    for (i,j),x in P.items():
        for (k,l),y in Q.items():
            b=i+k,j+l;A[b]=A.get(b,Z)+x*y
    return {ij:c for ij,c in A.items()if c}
def deg(P):return tuple(max((a[j]for a in P),default=0)for j in range(2))
def partial(P,k):
    return {(i-1+k,j-k):c*(j if k else i) for (i,j),c in P.items()if (j if k else i)}
def change(P,a,b,c,d):
    # Substitute (a+b*x, c+d*y).
    A={}
    for (i,j),t in P.items():
        for r in range(i+1):
            v=t*comb(i,r)*a**(i-r)*b**r
            if v:
                for s in range(j+1):
                    A[r,s]=A.get((r,s),Z)+v*comb(j,s)*c**(j-s)*d**s
    return {ij:t for ij,t in A.items() if t}
def value(P,x,y):return sum((c*x**i*y**j for (i,j),c in P.items()),Z)
def coeff2(P,m,n):
    a=[[Z]*(n+1)for i in range(m+1)]
    for (i,j),t in P.items():
        for k in range(i,m+1):a[k][j]+=t*F(comb(k,i),comb(m,i))
    return sum((bern(v,n)for v in a),[])
def grid(H,box,p,q):
    a,b,c,d=box
    return list(zip(*(coeff2(change(t,a,b-a,c,d-c),p,q)for t in H)))
def facets(controls,p,q):
    M=[controls[i:i+q+1]for i in range(0,len(controls),q+1)]
    cols=[split(r)for r in zip(*M)]
    for X in zip(*cols):
        for Y in zip(*(split(list(row))for row in zip(*X))):
            yield [v for row in Y for v in row]
