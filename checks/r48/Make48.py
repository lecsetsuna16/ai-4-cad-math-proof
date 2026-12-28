"""Public synthetic input writer. No basis, solution, pivot or label in the input."""
from fractions import Fraction as F
from collections import defaultdict
import json

def geometry():
    return dict(knots=[[0,0,0,1,1,1]]*2,
        holes=[['1/4','1/4','1/16'],['3/4','1/2','1/12']],
        net=[[str(2*i),str(j),str(F(i*j,50)),str((1,F(3,4),1)[i]*(1,F(5,4),1)[j])]
            for i in range(3) for j in range(3)], tau_um=5)

def make(mix):
    # Sparse expansion by repeated distribution of monomial lists.
    def add(*terms):return sum(terms,[])
    def mul(*args):
        terms=[(F(1),(0,)*4)]
        for factor in args:
            terms=[(a*b,tuple(x+y for x,y in zip(i,j))) for a,i in terms for b,j in factor]
        return terms
    def C(x):return [(F(x),(0,)*4)]
    def cyl(s,t):return add(mul(s,s),mul(t,t),C('-1/4'))
    def dump(h):
        terms=defaultdict(F)
        for a,i in h:terms[i]+=a
        return [[list(i),str(a)] for i,a in sorted(terms.items()) if a]
    fields=[[(F(1),tuple(int(j==i) for j in range(4)))] for i in range(4)]
    x,y,z,w=fields
    if mix:
        p=cyl(add(x,w),y);q=cyl(y,add(z,w))
        R=mul(C('1/1024'),p,q,q,q)
    else:
        R=mul(cyl(z,w),cyl(x,y),cyl(add(x,mul(C(-1),z)),add(y,mul(C(-1),w))))
    peaks=[add(C(5),mul(R,add(C(1),mul(C('1/4'),s)))) for s in (x,z)]
    H=[peaks[0]]+[add(C(2),fields[i%4]) for i in range(7)]+[peaks[1]]
    return dict(**geometry(),dimension=4,dz_um=[dump(h) for h in H])

def data():
    return [make(False),make(True)]

if __name__=='__main__':
    print(json.dumps(data(),separators=(',',':')))
