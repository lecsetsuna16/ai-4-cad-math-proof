"""Alternate verification of the sharp coefficient and every exclusion.
No imports of the previous root or LP routines. Closed half-bin relaxation
at a rational cap, using integer vertices of 2D half-plane intersections."""
from fractions import Fraction as F
from itertools import product,combinations
from math import gcd,lcm
from pathlib import Path
import json
O=F(1)
if not __debug__:raise RuntimeError('assertions required')
def closed(K,a):
    s=a*3*O/5
    L=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(2,-2,3),(-2,2,3)]
    for j,k in enumerate(K):
        z=k+a*F(5981,10000)
        if a*z>0:z*=F(1000000,999999)
        x,y=[(5*O/4,s/5),(-s/5,5*O/4),(-5*O/4+s/5,-5*O/4-s/5)][j]
        u,v=[(1,2),(2,1),(1,3)][j]
        row=(x-z*u/512,y-z*v/512,z-s)
        N=lcm(*(t.denominator for t in row));L.append(tuple(int(a*N*t) for t in row))
    for (x,y,z),(p,q,r) in combinations(L,2):
        W=x*q-y*p;X=z*q-y*r;Y=x*r-z*p
        if W and all((u*X+v*Y-b*W)*W<=0 for u,v,b in L):return True
    return False
def add(a,b):return [a[i]+b[i] for i in range(4)]
def mul(a,b):return [sum(a[j]*b[i-j] for j in range(i+1)) for i in range(4)]
def neg(a):return [-x for x in a]
def test():
    S=json.loads(Path('Sharp36.json').read_text())
    sides=[0,0];survive=[]
    for k in product(range(-3,4),range(-3,4),range(-4,5)):
        A=closed(k,-1);B=closed(k,1);sides[0]+=A;sides[1]+=B
        if A and B:survive.append(k)
        ans=S['lookup'][','.join(map(str,k))]
        assert ans=='pass' or not A
        assert ans=='reject' or not B or k==(1,1,-2)
    assert survive==[(1,1,-2)]
    # Independent six-term expansion of det[A | upper - g].
    D=F(1000000,999999)
    R=[(125,12,1,2,F(3,2)*D,D),(-12,125,2,1,F(3,2)*D,D),
       (-113,-137,1,3,-F(3,2),O)]
    M=[]
    for a,b,u,v,c,t in R:
        M.append([[a*O/100-c*u/512,-t*u/512,0,0],[b*O/100-c*v/512,-t*v/512,0,0],[c-3*O/5,t,0,0]])
    p=[0]*4
    for j in range(3):
        p=add(p,mul(M[0][j],mul(M[1][j-2],M[2][j-1])))
        p=add(p,neg(mul(M[0][j],mul(M[1][j-1],M[2][j-2]))))
    d=lcm(*(v.denominator for v in p));q=[int(d*v)for v in p];G=gcd(*q)
    assert [v//G for v in q]==S['polynomial']
    assert min(q[1:])>0
    for i,n in enumerate(S['scaled_nm']):
        assert (2*i-1)*sum(v*F(n,10**21)**j for j,v in enumerate(q))>0
    print('PASS 441 closed relaxations',sides,'intersection',survive,'independent determinant')
if __name__=='__main__':test()
