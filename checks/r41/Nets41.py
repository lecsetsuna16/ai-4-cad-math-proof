"""Generate exact common-knot, positive-weight tensor-product splines. All coordinates mm.
The trim components are specified in the global, unnormalised chart. Closed edges retained."""
from fractions import Fraction as F
from itertools import product
from math import comb,gcd,lcm
from pathlib import Path
import json,gzip
if not __debug__:raise RuntimeError
zero={(0,0):F(0)}
def c(x):return {(0,0):F(x)}
one=c(1)
def add(*P):
    A={}
    for p in P:
        for t,x in p.items():A[t]=A.get(t,0)+x
    return {i:t for i,t in A.items()if t}
def scale(p,k):return {i:v*k for i,v in p.items()if v*k}
def mul(*Q):
    R=one
    for a in Q:
        V={}
        for (i,j),x in R.items():
            for (k,l),y in a.items():V[i+k,j+l]=V.get((i+k,j+l),0)+x*y
        R=V
    return R
def axis(l,r,j):return add(c(l),{(1-j,j):F(r-l)})
def squares(p):return mul(p,p)
def bump(p,offset,invrad):
    t=scale(add(p,c(-offset)),invrad);q=add(one,scale(squares(t),-1))
    return mul(q,q,q)
def arc(p,x0):
    k=(x0+1)//2
    t=add(p,c(-2*k));z=squares(t)
    return scale(add(one,scale(z,-1)),(-1 if k%2 else 1)),scale(t,2*(-1 if k%2 else 1)),add(one,z)
def wave(p,l):
    k=int(2*l);t=add(scale(p,2),c(-k))
    return scale(mul(t,add(one,scale(t,-1))),4*(-1 if k%2 else 1))
def control(P,m,n):
    assert all(a<=m and b<=n for a,b in P)
    # power basis in local [0,1]^2 to Bernstein, separable
    D=[[P.get((a,b),F(0))for b in range(n+1)]for a in range(m+1)]
    for d in [m,n]:
        D=[[sum(F(comb(i,a),comb(d,a))*A[a]for a in range(i+1))for i in range(d+1)]for A in zip(*D)]
    return D
def knot(L,m):return [L[0]]+[q for q in L for _ in range(m)]+[L[-1]]
def assembly(U,V,m,n,make):
    net=[[None]*(1+n*(len(V)-1))for _ in range(1+m*(len(U)-1))]
    for i,(l,r)in enumerate(zip(U,U[1:])):
        for j,(a,b)in enumerate(zip(V,V[1:])):
            P=make(axis(l,r,0),axis(a,b,1),l,r,a,b)
            M=[control(t,m,n)for t in P]
            for x,y in product(range(m+1),range(n+1)):
                h=tuple(A[x][y]for A in M);assert h[3]>0
                u,v=i*m+x,j*n+y
                assert net[u][v]is None or net[u][v]==h
                net[u][v]=h
    # Equalities of actual homogeneous coefficients across seams checked above.
    d=lcm(*(x.denominator for row in net for P in row for x in P))
    return dict(degrees=[m,n],knots=[list(map(str,knot(S,k)))for S,k in ((U,m),(V,n))],
                divisor=d,H=[[[int(x*d)for x in P]for P in row] for row in net])
def saddle(amplitude):
    U=[F(0),F(33,16),F(35,16),F(4)]
    def make(x,y,l,r,a,b):
        u=add(x,scale(bump(x,F(17,8),16),amplitude)) if l==U[1] else x
        return u,y,scale(mul(u,y),F(1,100)),one
    return assembly(U,[F(0),F(2)],6,1,make)
def torus(kind,w=1):
    U=list(map(F,[0,'1/4',1,2,3,'15/4',4]))
    V=list(map(F,[-1,0,1,'9/8','5/4','3/2']))
    deg=8
    if kind.startswith('arch'):
        U=[F(i,2)for i in range(9)];V=[F(i,2)for i in range(-2,4)];deg=4
    def make(s,t,l,r,a,b):
        X,Y,U0=arc(s,l);u,v,V0=arc(t,a)
        W=mul(U0,V0);N=[mul(X,u),mul(Y,u),mul(U0,v)]
        Q=[add(c0,scale(mul(V0,g),4))for c0,g in zip(N,[X,Y,zero])]
        if kind.startswith('arch'):
            D=one
            f=add(c(F(47,10)),scale(add(wave(s,l),wave(t,a)),F(2,5))) if kind=='arch' else c(F(9,2))
        else:
            g=zero
            if (r<=F(1,4) or l>=F(15,4))and a>=1 and b<=F(5,4):
                g=mul(bump(s,0 if l==0 else 4,4),bump(t,F(9,8),8))
            D=add(one,scale(g,w-1));f=zero if kind=='ref' else add(scale(D,2),scale(g,5*w))
        return [add(mul(z,D),scale(mul(n,f),F(1,1000)))for z,n in zip(Q,N)]+[mul(W,D)]
    A=assembly(U,V,deg,deg,make);assert A['H'][0]==A['H'][-1];return A
def run():
    N={'saddle0':saddle(0),'saddle1':saddle(F(3,500)),
       'torus':torus('ref'),'wave':torus('arch'),'constant':torus('arch0')}
    for w in [F(1),F(37,27),F(37,18),F(259,81),F(4)]:N['w'+str(w)]=torus('variable',w)
    trim={'saddle':dict(outer=['0','4','0','2'],disks=[['1/2','1','1/4'],['7/2','1','1/4']]),
          'torus':dict(outer=['0','4','-1','3/2'],u_period='4',
            disks=[['121/128','9/8','1/16'],['17/8','-5/8','1/16']],
            slot=['-3/8','7/8','17/16','19/16'])}
    Path('Surfaces41.json.gz').write_bytes(gzip.compress(json.dumps(dict(nets=N,trim=trim),sort_keys=True,separators=(',',':')).encode(),mtime=0))
    print([(k,len(t['H']),len(t['H'][0]),str(min(F(p[-1],t['divisor']) for v in t['H']for p in v)))for k,t in N.items()])
if __name__=='__main__':run()
