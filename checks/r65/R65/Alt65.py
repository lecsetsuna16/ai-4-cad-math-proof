"""Second proof of the local inequality. No NumPy and no imports from the generator.
The tensor is packed in 96-bit lanes in a Python integer. Rounding is downwards."""
from fractions import Fraction as R
from math import comb,prod,lcm
from itertools import combinations,product
from pathlib import Path
import json
home=Path(__file__).resolve().parent
N=(5,5,6,5,5)
shape=tuple(1+i for i in N)
K=prod(shape);B=1<<54;unit=1<<48
D=1<<24;stride=96
ones=((1<<(stride*K))-1)//((1<<stride)-1)
flag=ones<<95
def add(A,B,f=1):
    for i,x in B.items():A[i]=A.get(i,0)+x*f
    return A
def mul(A,B):
    C={}
    for i,x in A.items():
        for j,y in B.items():
            k=tuple(sorted(i+j));C[k]=C.get(k,0)+x*y
    return C
def threshold():
    # Bisection on h instead of v. The derivative of the v cubic is positive.
    def sign(h):return 960-1680*h**2+1036*h**4-225*h**6
    a,b=R(1275,1000),R(1276,1000)
    assert 3360**2<4*2880*1036 and sign(a)>0>sign(b)
    for i in range(101):
        m=(a+b)/2
        if sign(m)>0:a=m
        else:b=m
    assert b-a<R(1,10**33)
    assert (3-R(742,1000)**2)**2<6
    return a
def polynomial():
    h=threshold()
    # Prefix positions and central midpoint. Use even elementary symmetric functions.
    points=[{}]
    for j in range(5):points.append(add(points[-1].copy(),{():h,(j,):1}))
    # No binary floats in the polynomial.
    c={k:R(v,2) for k,v in add(points[2].copy(),points[3]).items()}
    roots=[add(P,c,-1) for P in points]
    F={}
    for n,M in [(0,15),(2,3),(4,1),(6,1)]:
        for subset in combinations(roots,n):
            T={():1}
            for P in subset:T=mul(T,P)
            add(F,T,M)
    Q={(j,):F[(j,)] for j in range(5)}
    assert sum(Q.values())<-3-R(1,10**24)
    correction={}
    for num,u,v in json.loads((home/'shift.json').read_text()):
        assert isinstance(num,int)
        for w,t in [(u,num),(v,-num)]:
            assert 2<=len(w)<=5 and all(0<=i<=4 for i in w)
            add(correction,{tuple(sorted(w)):R(t,1000)})
            add(correction,{tuple(sorted(4-i for i in w)):R(t,1000)})
    # Sum on a formal cycle of length 11 and compare individual coefficients.
    total={}
    for j in range(11):
        for k,x in correction.items():add(total,{tuple(sorted((i+j)%11 for i in k)):x})
    assert not any(total.values())
    # Separate exact shift-class test without wrapping.
    Z={}
    for k,x in correction.items():add(Z,{tuple(i-k[0] for i in k):x})
    assert not any(Z.values())
    assert len(json.loads((home/'shift.json').read_text()))==58
    add(Q,correction)
    assert R(15*6*5*9**5,2*10**33)<R(1,10**24)
    assert R(13,10)**6*unit<10**24
    # Positive definiteness via exact Schur complements, not sampled eigenvalues.
    J={():R(1),(0,):-R(1,10),(1,):-R(2,25),(2,):R(27,200),(3,):-R(2,25),(4,):-R(1,10)}
    A=add(Q.copy(),mul(F,J),-1)
    L=[[R(A.get(tuple(sorted((i,j))),0),1+(i!=j))-(R(17,100) if i==j else 0)
        for i in range(5)] for j in range(5)]
    for j in range(5):
        assert L[j][j]>0
        for i,k in product(range(j+1,5),repeat=2):L[i][k]-=L[i][j]*L[j][k]/L[j][j]
    assert sum(abs(x)*R(1,1024)**(len(k)-2) for k,x in A.items() if len(k)>=3)<R(15,100)
    add(Q,{(i,i):-R(1,100) for i in range(5)})
    return Q,{k:-x for k,x in F.items()}
def choose(n,k):return comb(n,k) if 0<=k<=n else 0
def init(P):
    # Polar values: split k powers between j upper and n-j lower copies of the endpoint.
    assert all(all(t.count(i)<=N[i] for i in range(5)) for t in P if P[t])
    d=lcm(*(R(v).denominator for v in P.values()))
    V={tuple(t.count(i) for i in range(5)):int(d*v) for t,v in P.items() if v}
    for i in reversed(range(5)):
        n=N[i];p=lcm(*(comb(n,k) for k in range(n+1)))
        M=[[sum(choose(j,b)*choose(n-j,k-b)*209**b*(-1276)**(k-b) for b in range(k+1))
            *1000**(n-k)*(p//comb(n,k)) for k in range(n+1)] for j in range(n+1)]
        Z={}
        for x,c in V.items():
            for j in range(n+1):
                v=x[:i]+(j,)+x[i+1:];Z[v]=Z.get(v,0)+c*M[j][x[i]]
        V=Z;d*=p*1000**n
    items=[B-1+unit*V.get(t,0)//d for t in product(*(range(r) for r in shape))]
    assert min(items)>0 and max(items)<2*B
    return int.from_bytes(b''.join(t.to_bytes(12,'little') for t in items),'little')
def masks(j):
    step=stride*prod(shape[j+1:])
    n=N[j]
    # Lowest 55 bits of each digit. Repeat generated mask across slices.
    m=(ones&((1<<step)-1))*((2*B)-1)
    m*=((1<<(K*stride))-1)//((1<<((n+1)*step))-1)
    return step,[m<<(k*step) for k in range(n+1)]
MASKS=[masks(j) for j in range(5)]
def halves(A,j):
    d,L=MASKS[j];n=N[j]
    x=A&L[0];y=A&L[n]
    for i in range(1,n+1):
        A+=A>>d
        x|=((A>>i)&L[0])<<(i*d)
        y|=(A>>i)&L[n-i]
    return x,y
def run():
    assert __debug__ and 2*B*2**6<1<<63 and (2*B)*(33*D)<1<<95
    Q,V=map(init,polynomial())
    trace=json.loads((home/'blocks.json').read_text())
    count=[0]*4
    def visit(k,A,C,x,y):
        w=trace[k];k+=1
        assert type(w)==int
        if w==-2:
            count[3]+=1
            assert all(abs(v)<=R(1,1024) for v in x+y)
        elif w==-1:
            count[2]+=1
            assert ((C+ones*((1<<95)-B-1))&flag)==flag
        elif w>=0:
            assert w<=32*D
            count[int(w>0)]+=1
            assert ((A*D+C*w+ones*((1<<95)-B*(D+w)))&flag)==flag
        else:
            j=-3-w;assert 0<=j<5
            u=x.copy();v=y.copy();v[j]=u[j]=(x[j]+y[j])/2
            a,b=halves(A,j);c,d=halves(C,j)
            return visit(visit(k,a,c,x,v),b,d,u,y)
        return k
    assert visit(0,Q,V,[R(-1276,1000)]*5,[R(209,1000)]*5)==len(trace)
    assert len(trace)==6813 and count==[459,2870,61,17]
    print('packed integer second proof PASS',len(trace),count)
if __name__=='__main__':run()
