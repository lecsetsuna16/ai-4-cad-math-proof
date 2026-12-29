"""The standalone quintic prefix versus a prefix augmented by the far endpoint."""
from fractions import Fraction as Q
from math import comb
from itertools import product
from VerifyLine import directpower,val
def add(*terms):
    return [sum(p[i] for p in terms if i<len(p)) for i in range(max(map(len,terms)))]
def mul(p,r):
    A=[0]*(len(p)+len(r)-1)
    for i,u in enumerate(p):
        for j,v in enumerate(r):A[i+j]+=u*v
    return A
def check_basis(m,x):
    # Coefficient identities have degrees at most five in m and at most five in x.
    u=m*x;r=x*(1-x);v=m*r;xi=1-2*x;N=2*v*(v-r)
    X=[-u,1]
    B=[[1],X,add(mul(X,X),[-xi*z for z in X],[-v])]
    moments=[sum(y*x**j for j,y in enumerate(directpower(m,(0,)*k,1))) for k in range(6)]
    E=lambda f:sum(a*b for a,b in zip(f,moments))
    J=[[0,v,0],[v,xi*v,N],[0,N,2*xi*N]]
    for i,j in product(range(3),repeat=2):
        f=mul(B[i],B[j])
        assert E(f)==([1,v,N][i] if i==j else 0)
        assert E(mul(X,f))==J[i][j]
def run():
    for m,x in product(range(6,13),[Q(i,8) for i in range(1,8)]):check_basis(m,x)
    # At the boundary H=256.
    t=Q(515,2);v=21846
    assert 21845<Q(65536,3)*(1+Q(1,300001))<21846
    assert t*(t-1)>v and (t-2)*(t*(t-1)-v)-2*v*t==Q(344901,8)>0
    assert t*Q(21848,21842)<Q(2576,10)
    assert Q(23721,300000)<Q(8,100)
    assert 23721+Q(8,100)+Q(2576,10)<23979
    M=300001;m=M+1;x=Q(9079,114823)
    R=(23465,23466,23721,23722);J=23978
    assert 65536-3*M*x*(1-x)==Q(4068016,13184321329)>0
    P=val(m,(J,)+R,-1,x)
    assert P==-Q(206378019660841707712042713600,19959260564010878111970343)<0
    assert all((J-k)*(k-23465)*(k-23466)*(k-23721)*(k-23722)>=0 for k in range(J+1))
    assert m>J
    print('standalone quintic endpoint 23979, 23978 fails',P)
    print('Gram products, determinant, rational margins PASS')
if __name__=='__main__':run()
