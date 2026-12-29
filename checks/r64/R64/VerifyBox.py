"""Reused R63 checker. Rebuild polynomial bounds by integer sampling at unisolvent nodes and basis inversion."""
from fractions import Fraction as Q
from math import comb,prod,lcm
from itertools import combinations,product
from pathlib import Path
import json
def inverse(A):
    n=len(A);M=[[Q(t) for t in row]+[Q(i==j) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        k=next(i for i in range(j,n) if M[i][j])
        M[k],M[j]=M[j],M[k]
        M[j]=[z/M[j][j] for z in M[j]]
        for i in range(n):
            if i!=j:M[i]=[x-M[i][j]*y for x,y in zip(M[i],M[j])]
    return [r[n:] for r in M]
def sample(i,L,a,u,v,xi,kappa):
    # Scale all lengths by D. u,v are interpolation indices for r and w.
    D=1024
    T=[64*(4*a+u)-j*(D-v*h) for j,h in zip(range(-2,3),L) if i!=j]
    value=(6*prod(T)+2*D**2*sum(x*y for x,y in combinations(T,2))+
           2*xi*v*D**2*sum(T)+2*D**4+kappa*v*v*D**2)
    return -value if i%2 else value
def run():
    saved=json.loads(Path(__file__).with_name('cell.json').read_bytes())
    assert [saved[k] for k in ['c','H','N','scale']]==[16,256,4,144*1024**4]
    J=range(5)
    P=inverse([[Q(comb(4,j)*i**j*(4-i)**(4-j),4**4) for j in J] for i in J])
    l=lcm(*(x.denominator for row in P for x in row))
    A=[[int(x*l) for x in row] for row in P]
    output=[]
    for i in range(-2,3):
        best=None;zeros=total=0
        for L in product(*[([0] if j in (0,i) else [12,21]) for j in range(-2,3)]):
            for a,xi,k in product(range(-2,2),[-1,1],[-1,2]):
                F=[[sample(i,L,a,u,v,xi,k) for v in J] for u in J]
                C=[[sum(A[u][b]*F[b][v] for b in J) for v in J] for u in J]
                for u,v in product(J,J):
                    h=144*sum(C[u][b]*A[v][b] for b in J)
                    assert h>=0 and h%(l*l)==0
                    total+=1
                    if not h:zeros+=1
                    elif best is None or h//(l*l)<best:best=h//(l*l)
        output.append([i,total,zeros,best])
    assert output==saved['checks']
    print('exact tensor inverse',output)
    print('five-point box PASS',sum(t[1] for t in output),'coefficients')
if __name__=='__main__':run()
