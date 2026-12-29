"""Certified integer restriction of rational tensor surfaces. numpy int64 contractions only."""
from fractions import Fraction as Q
import numpy as np
from functools import lru_cache
from math import comb
from itertools import product
S=2**38; B=2**29
def interval(x):
    x=Q(x)*S
    return (int(x//1),-int(-x//1))
zero=(0,0);one=(S,S)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def neg(a):return -a[1],-a[0]
def sub(a,b):return a[0]-b[1],a[1]-b[0]
def mul(a,b):
    x,y=a;u,v=b
    z=(x*u,x*v,y*u,y*v)
    return min(z)//S,-((-max(z))//S)
def mix(a,b,t):
    # coordinatewise interval convex blend
    return min((S-i)*a[0]+i*b[0] for i in t)//S,-(min((i-S)*a[1]-i*b[1] for i in t)//S)
def negv(x):return tuple(neg(a) for a in x)
def minus(x,y):return tuple(map(sub,x,y))
def plus(x,y):return tuple(map(add,x,y))
def times(x,s):return tuple(mul(a,s) for a in x)
def vMix(x,y,t):return tuple(mix(a,b,t) for a,b in zip(x,y))
def basis(p,q,A,Bb):
    return Q(comb(p,A)*comb(q,Bb),comb(p+q,A+Bb))
def acc(M,N):
    # exact Bernstein product
    a,b=M.shape;c,d=N.shape
    Z=np.zeros((a+c-1,b+d-1),dtype=object)
    for i,j in product(range(a),range(b)):
        if M[i,j]:Z[i:i+c,j:j+d]+=N*(M[i,j]*comb(a-1,i)*comb(b-1,j))
    return Z
def timesbin(M):
    a,b=M.shape
    return np.array([[M[i,j]*comb(a-1,i)*comb(b-1,j) for j in range(b)] for i in range(a)],object)
def make(H,p,q):
    assert len(H)==(p+1)*(q+1)
    M=np.array([list(map(Q,z)) for z in H],object).reshape((p+1,q+1,-1)).transpose(2,0,1)
    D=M[-1]
    assert min(D.flat)>0
    W=timesbin(D)
    rows=[acc(A,W) for A in M]
    for k,n in enumerate([p,q]):
        if not n:continue
        dD=np.diff(D,axis=k)*n
        for A in M[:-1]:
            Z=acc(np.diff(A,axis=k)*n,W)-acc(dD,timesbin(A))
            rows.append(np.concatenate((Z,np.zeros_like(Z.take([0],axis=k))),axis=k)+np.concatenate((np.zeros_like(Z.take([0],axis=k)),Z),axis=k))
    K=timesbin(np.ones(rows[0].shape,object))
    return np.array([r/K for r in rows],object).transpose(1,2,0)
@lru_cache(32768)
def restrict(n,x,y):
    # Floor each entry of the exact nonnegative blossom matrix, row sum deficit kept.
    assert 0<=x<=y<=S
    if n==0:return np.array([[B]],np.int64),0
    def row(i):
        C=[1]
        for a in [x]*(n-i)+[y]*i:
            C=[l*(S-a)+r*a for l,r in zip(C+[0],[0]+C)]
        return [z*B//(S**n) for z in C]
    M=np.array([row(i) for i in range(n+1)],np.int64)
    d=int(B-M.sum(axis=1).min())
    assert 0<=d<=n
    return M,d
class Tensor:
    def __init__(self,H,p,q=0):
        V=make(H,p,q);self.p=p*2;self.q=q*2;self.dim=len(H[0])-1
        s=2**66
        a=max(abs(x) for x in V.flat)
        while s*a>2**30:s//=2
        assert s
        self.A=np.array([round(x*s) for x in V.flat],np.int64).reshape(V.shape)
        self.m=int(np.abs(self.A).max())
        assert self.m<=2**30
        self.s=s
    def bound(self,x,y=zero):
        T=self.A;d=self.dim;m=self.m
        A,a=restrict(self.p,*x);H,h=restrict(self.q,*y)
        a1=(A@T.reshape(self.p+1,-1)//B).reshape(T.shape)
        R=(H@a1)//B
        # exact entry error <= 1/2 + 2 floor operations + two stochastic matrix deficits
        e=3+((a+h)*m+B-1)//B
        D=R[:,:,d];assert int(D.min())>e, 'positive ratio unresolved'
        # Round ratios by integer division; avoid overflow at large geometric scales.
        raw=R.reshape((-1,R.shape[-1]))
        W=raw[:,d,None];shift=min(38,61-(self.m+e).bit_length())
        U=raw+e;L=raw-e
        low=((L<<shift)//np.where(L<0,W-e,W+e)).min(axis=0)
        hi=(-(((-U)<<shift)//np.where(U<0,W+e,W-e))).max(axis=0)
        vals=[(int(l)<<(38-shift),int(h)<<(38-shift)) for l,h in zip(low,hi)]
        return (tuple(vals[:d]),tuple(vals[d+1:2*d+1]),tuple(vals[2*d+1:]))
def composite(f,x,y):
    A,U,V=f.bound(*x)
    return A,plus(times(U,y[0]),times(V,y[1]))
def tile(u,l,o):
    # u named row order, l and o are 2d endpoint jets
    return vMix(l[0],o[0],u),vMix(l[1],o[1],u),minus(o[0],l[0])
def det(a,b):return sub(mul(a[0],b[1]),mul(a[1],b[0]))
