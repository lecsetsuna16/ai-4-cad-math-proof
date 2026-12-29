"""Chain designer. Pure integer endpoints and tie tests for all layers."""
from math import isqrt,comb
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
root=Path(__file__).resolve().parent
def jump(m,a):
    assert m>=2 and 0<=a<m
    return (m*a+m-2*a+isqrt(4*a*(m-a)*(m-1)))//m
def chain(m,degree=3):
    assert degree in (2,3) and m>=0
    if m<=degree:return tuple(range(m+1))
    if degree==2:
        V=[0]
        while V[-1]<m:V.append(jump(m,V[-1]))
        return tuple(V)
    M=m-1;V=[0,1]
    while V[-1]<M:
        a=V[-1]
        b=min(jump(M,a),1+jump(M,a-1))
        assert b>a
        V.append(b)
    return tuple(V+[m])
def overlap(m):
    assert m>=3
    M=m-1
    return tuple(sorted(set([0,m]+[x+int(2*x<=M) for x in chain(M,2)])))
def layer_bounds(q):
    assert q>=3
    n=q+3
    up=2*sum(len(chain(i)) for i in range(n+1))-n-1
    return up-n+1-2*(q==3),up
def tables(q):
    n=q+3
    lo={(i,n-m) for m in range(n+1) for i in chain(m)}
    flip=lambda S:{(n-i,n-j) for i,j in S}
    U=lo|flip(lo)
    T=U-{(i,n-i) for i in range(1,n)}
    if q==3:T-={(0,3),(6,3)}
    L,H=layer_bounds(q)
    assert (len(T),len(U))==(L,H)
    return [sorted((n+1)*i+j for i,j in K) for K in (T,U)]
def generate():
    A=[(q,*layer_bounds(q)) for q in [*range(3,15),16,32,64,128,256,512,1024,4096]]
    (root/'counts.csv').write_bytes(('q,lower,upper\n'+''.join('%d,%d,%d\n'%r for r in A)).encode())
    B={m:dict(opt=chain(m),quadratic=chain(m-1,2),splice=overlap(m)) for m in range(3,65)}
    (root/'chains.json').write_text(json.dumps(B,separators=(',',':')),encoding='ascii')
    print(A)
if __name__=='__main__':generate()
