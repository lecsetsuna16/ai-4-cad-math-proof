"""A box-sum (discrete spline) adversary, avoiding the smooth bump estimate."""
from math import comb,isqrt
from fractions import Fraction as Q
def rows(p,q):
    n=p+q;L=max(1,isqrt(q)//(p+1))
    V=[1]
    for _ in range(p+1):
        W=[0]*(len(V)+L-1)
        for i,a in enumerate(V):
            for j in range(L):W[i+j]+=a
        V=W
    left=(q+1-len(V))//2
    assert left>=0 and sum(V)==L**(p+1) and max(V)*(p+1)>=L**p
    A=[0]*left+V+[0]*(q+1-left-len(V))
    x=[Q((-1)**i*a,comb(q,i)) for i,a in enumerate(A)]
    Y=[]
    for j in range(n+1):
        val=sum(x[j-k]*comb(q,j-k)*comb(p,k) for k in range(p+1) if 0<=j-k<=q)
        m=(j-left)//L
        assert val==((-1)**(j+m)*comb(p,m) if 0<=m<=p else 0)
        Y.append(val/comb(n,j) if val else Q(0))
    return max(map(abs,x))/max(map(abs,Y))
def run():
    for p in [1,2,3,4]:
        print('box-sum p',p,[round(float(rows(p,q)),5) for q in (64,256,1024)])
if __name__=='__main__':run()
