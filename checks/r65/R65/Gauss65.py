"""Independent Gaussian Lagrange calculations, rational boxes, and small pattern comparisons."""
from fractions import Fraction as Q
from math import comb,prod,factorial
from itertools import product
def moment(j):
    return prod(range(1,j,2)) if j%2==0 else 0
def linear(P,k):
    return [(P[j-1] if j else 0)-(k*P[j] if j<len(P) else 0) for j in range(len(P)+1)]
def polynomial(roots,sign=1):
    C=[sign]
    for r in roots:C=linear(C,r)
    return C
def gaussian(C,t,v):
    return sum(y*comb(i,j)*t**(i-j)*moment(j)*v**(j//2) for i,y in enumerate(C) for j in range(0,i+1,2))
def bern_basis(k,n,a,b,l):
    return sum(Q(comb(l,j)*comb(n-l,k-j),comb(n,k))*a**(k-j)*b**j
               for j in range(k+1) if k-j<=n-l)
def box(c,i,j):
    return sum(Q(y*comb(d,u)*moment(u))*bern_basis(d-u,6,-Q(1,2),Q(1,2),i)*
               bern_basis(u//2,3,Q(61,100),Q(62,100),j)
               for d,y in enumerate(c) for u in range(0,d+1,2))
def cubic(v):return ((960*v-1680)*v+1036)*v-225
def outer(y,v):
    return 64*y**6+(960*v-560)*y**4+(2880*v**2-3360*v+1036)*y**2+cubic(v)
def five():
    # Identities in the phase r have degree at most four.
    for r in map(Q,range(-2,3)):
        for i in range(-2,3):
            roots=[k for k in range(-2,3) if k!=i]
            d=prod(i-k for k in roots)
            t=r if i>=0 else -r
            w=(Q(2,3)-3*r**2/4+r**4/4 if i==0 else
               (1+t)**2*(1+t-t**2)/6 if abs(i)==1 else
               t**2*(1+t)**2/24)
            assert gaussian(polynomial(roots),r,Q(1,3))==d*w
    print('five-node calibration PASS')

def hermite():
    five()
    # The two eigenvalue parameters solve z^2 - 6z + 3 = 0.
    H=[3,0,-6,0,1]
    assert gaussian(H,0,1)==gaussian([0,0]+H,0,1)==0
    assert 4*2880*1036>3360**2
    a=Q('0.614557502816775122244198889751736')
    assert cubic(a)<0<cubic(a+Q(1,10**33))
    assert 960*Q(61,100)>560
    R=[Q(k,2) for k in [-5,-3,-1,1,3,5]]
    for t,v in product(range(-3,4),range(4)):
        assert gaussian(polynomial(R),Q(t),Q(v))*64==outer(t,v)
    for i in range(-3,4):
        roots=[k for k in range(-3,4) if k!=i]
        d=prod(i-k for k in roots);C=polynomial(roots)
        if abs(i)==3:
            assert d==720
            for r,v in product(range(-3,4),range(4)):
                assert gaussian(C,Q(r),Q(v))*64==outer(r+Q(1 if i>0 else -1,2),v)
        else:
            Z=[box(C,s,t)/d for s,t in product(range(7),range(4))]
            print('Gaussian weight',i,'Bernstein minimum',min(Z))
            assert min(Z)>0
    # One strictly failing nonuniform test. Coordinates in units of h_*.
    # If the interval sequence repeats, consecutive 5-gap sums must also satisfy the global proof.
    for T in [(Q(9,10),Q(11,10)),(Q(9,10),Q(1),Q(11,10))]:
        z=[]
        for i in range(len(T)):
            u,b,c,d,e=[T[(i+j)%len(T)] for j in range(5)]
            C=polynomial([-c/2-b-u,-c/2-b,-c/2,c/2,c/2+d,c/2+d+e])
            coeff=[C[2*j]*moment(2*j) for j in range(4)]
            high=sum(y*(a+int(y>0)*Q(1,10**33))**j for j,y in enumerate(coeff))
            z.append(high)
        assert min(z)<0
        print('period',len(T),'negative phase',z.index(min(z)),'expectation upper (scaled, 1/1e6)',min(z)*10**6//1+1)
    print('Gaussian, Hermite and period checks PASS')
if __name__=='__main__':hermite()
