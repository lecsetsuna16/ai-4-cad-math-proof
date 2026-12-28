"""From a proposed source family to rational outer circles and a continuous cover obstruction."""
from Check46 import keep,form,pt,product,Path,json,Q
from NoSeven46 import masks,impossible
from itertools import combinations
import sys
def ceiling(U,r,n):
    p,q,c,*z=U
    Z=z[:7];L,x,y,d,u,v=z[7:]
    assert L>0 and 0<=min(p,q) and max(p,q)<Q(1,2) and 0<c<=Q(1,4)
    assert 4<7-(4+c)/(1+p+q)<Q(19,4)
    assert Q(119,32)<=5+(2*p-1-c+Z[5])/(1+p)<Q(159,32)
    for t,(i,j) in zip(Z,list(product(range(3),repeat=2))[1:-1]):
        assert abs(t)<=r*(1+(p*i+q*j)/2)
    def eq(T):
        o,s,t,l,*b=T
        f=2*p*s+2*q*t+l-c+sum(m*a for m,a in zip(b,Z))
        disk=2*x*s+2*y*t+l-d
        return f,L*disk
    assert keep((u,v))
    assert eq(form(u,u,v,v))[0]>(1+p*u+q*v)/100
    I=[(Q(i,n),Q(i+k,n))for i in range(n)for k in [0,1]]+[(Q(1),Q(1))]
    for a,b in product(I,repeat=2):
        f,cap=eq(form(*a,*b))
        assert f<=cap
    return x,y,d
def cut(C):
    r=Q(C['radius']);n=C['n']
    P=[ceiling(pt(a),r,n)for a in C['sources']]
    M=masks(P);assert impossible(M,2**len(P)-1,True)
    print('excluded any seven at',r*1000,'nm',len(P),'nets, positive-denominator Bernstein majorants')
def create(file):
    h,n,A=json.loads(Path(file).read_bytes())
    d=2**40
    def fix(row):
        z=[Q(round(d*x),d)for x in row[3:]]
        X,Y,C,L=z[10:14]
        return z[:10]+[L,Q(round(X*d/L),d),Q(round(Y*d/L),d),Q(C*d//L-5,d),*z[14:]]
    U=[fix(x) for x in A]
    C=dict(radius=str(Q(str(h))),n=n,sources=U)
    cut(C)
    Path('Outer46.json').write_text(json.dumps(C,default=str,separators=(',',':'))+'\n')
if __name__=='__main__':
    if len(sys.argv)>1:create(sys.argv[1])
    else:cut(json.loads(Path('Outer46.json').read_bytes()))
