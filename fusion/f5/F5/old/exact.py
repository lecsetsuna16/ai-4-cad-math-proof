"""Exact tensor algebra for the constructor. No external dependencies."""
import json
from fractions import Fraction as R
from itertools import product
from math import comb,prod
from pathlib import Path
O=R(1);Z=R(0);L=100000
def dump(p,obj):
    with Path(p).open("xb") as f:f.write((json.dumps(obj,default=str,sort_keys=True,separators=(',',':'))+'\n').encode())
def load(p):return json.loads(Path(p).read_bytes(),parse_float=R)
def coeff(c,t):return sum(a*t**i for i,a in enumerate(c))
def solve(A,V):
    n=len(A);B=[list(map(R,a))+list(map(R,v)) for a,v in zip(A,V)]
    for i in range(n):
        k=next(j for j in range(i,n) if B[j][i])
        B[i],B[k]=B[k],B[i]
        t=B[i][i];B[i]=[a/t for a in B[i]]
        for j in range(n):
            if j!=i and B[j][i]:
                t=B[j][i];B[j]=[a-t*b for a,b in zip(B[j],B[i])]
    return [v[n:]for v in B]
def basis(T,p,t):
    A=[int(a<=t<b or a<t==b==T[-1]) for a,b in zip(T,T[1:])]
    for h in range(1,p+1):
        A=[((t-T[i])*A[i]/(T[i+h]-T[i])if T[i]<T[i+h]else Z)
           +((T[i+h+1]-t)*A[i+1]/(T[i+h+1]-T[i+1])if T[i+1]<T[i+h+1]else Z)
           for i in range(len(A)-1)]
    assert sum(A)==1
    return A
def transform(T,p):
    n=len(T)-1-p
    t=[sum(T[i+1:i+p+1])/p for i in range(n)]
    return t,solve([basis(T,p,a) for a in t],[[int(i==j)for j in range(n)]for i in range(n)])
def apply(A,V):
    return [[tuple(sum(x*y[k]for x,y in zip(row,col) if x)for k in range(4))for row in A]for col in zip(*V)]
def tensor(U,V,r,s,fun):
    x,A=transform(U,r);y,B=transform(V,s)
    return apply(B,apply(A,[[fun(u,v)for v in y]for u in x]))
class P:
    def __init__(self,z):
        if isinstance(z,P):self.c=z.c
        elif isinstance(z,dict):self.c={k:R(v) for k,v in z.items() if v}
        else:self.c={(0,0):R(z)} if z else {}
    def __neg__(self):return P({k:-v for k,v in self.c.items()})
    def __add__(self,y):
        c=self.c.copy()
        for k,v in P(y).c.items():c[k]=c.get(k,Z)+v
        return P(c)
    __radd__=__add__
    def __sub__(self,y):return self+-P(y)
    def __rsub__(self,y):return P(y)+-self
    def __mul__(self,y):
        c={};b=P(y)
        for (i,j),v in self.c.items():
            for (k,h),u in b.c.items():
                a=(i+k,j+h);c[a]=c.get(a,Z)+u*v
        return P(c)
    __rmul__=__mul__
    def __pow__(self,k):
        assert k>=0
        return prod([self]*k,start=P(1))
    def __truediv__(self,d):return self*(O/d)
    def bern(self,r,s):
        assert all(i<=r and j<=s for i,j in self.c)
        a=[[Z]*(s+1)for _ in range(r+1)]
        for (i,j),v in self.c.items():
            for h in range(i,r+1):a[h][j]+=v*R(comb(h,i),comb(r,i))
        return [sum((t*R(comb(h,j),comb(s,j))for j,t in enumerate(v[:h+1])if t),Z)
                for v in a for h in range(s+1)]
X=P({(1,0):1});Y=P({(0,1):1})
def net(H,r,s):
    B=list(zip(*(P(v).bern(r,s)for v in H)))
    assert all(row[3]>0 for row in B)
    return B
def knots(ts,r,k):
    return [v for t in ts for v in [t]*(r+1 if t in (ts[0],ts[-1])else r-k)]
