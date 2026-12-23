"""Independent R36 sum decoder audit, public input, exact rational polynomials.
Read the previous table only after deriving the new rule."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from math import gcd,lcm
import json
if not __debug__:raise RuntimeError("assertions required")
d=json.loads(Path('Panel36.json').read_text())
assert F(d['cap'])==F(1,16)
assert F(json.loads(Path('Sheet35.json').read_text())['cap'])==F(1,32)
g=F(d['g']);h=F(1,2);q=F('0.0981');a=F(d['a']);b=F(d['b'])
z=F(d['weight_unit']);m=1-F(d['rho_um'],d['size_um'])**2
D=[(i*z,j*z)for _,(i,j) in d['profiles']]
assert g==F(3,5) and a==F(5,4) and b==F(1,5) and m==F(999999,1000000)
A=[(a,b*g),(-b*g,a),(b*g-a,-a-b*g)]
delta=max(abs(x)+abs(y)for x,y in D)
err=h+q+F(7,2)*(delta+1-m)/(1-delta)
assert err<F(63,100) and 3*err-3*g<1 and 3*g-2*err>F(54,100)
assert all(1-abs(x)-abs(y)>0 for x,y in [(0,b),(-b,0),(b,-b)])
assert g-a-b*g-err>-2 and g+a+b*g-F(54,100)<2
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(u,k):return tuple(k*x for x in u)
def times(a,b):
    return tuple(sum(a[j]*b[i-j] for j in range(i+1))for i in range(4))
def sub(a,b):return plus(a,scale(b,-1))
def c(x):return (F(x),0,0,0)
def det(t,r):return sub(times(t[0],r[1]),times(t[1],r[0]))
def enclose(p,l,r):
    return (sum(min(v*l**i,v*r**i)for i,v in enumerate(p)),sum(max(v*l**i,v*r**i)for i,v in enumerate(p)))
def poly(p,t):return sum(v*t**j for j,v in enumerate(p))
def expand(K):
    # On [0,q], sign of k+1/2+eta never changes, including negative k.
    H=[scale((k+h,1,0,0),F(1) if k<0 else 1/m) for k in K]
    M=[[sub(c(t),scale(u,v)) for t,v in zip(x,y)]for x,y,u in zip(A,D,H)]
    C=[det(M[i-2],M[i-1])for i in range(3)]
    P=c(0)
    for v,r in zip(C,H):P=plus(P,times(v,sub(r,c(g))))
    for j in range(2):
        R=c(0)
        for v,w in zip(C,M):R=plus(R,times(v,w[j]))
        assert R==c(0)
    assert all(enclose(v,F(0),q)[0]>0 for v in C)
    return C,P
def upper_only(K):
    # Independent two-dimensional rejection after dropping openness at q.
    lines=[]
    for k,(c1,c2),(x,y) in zip(K,A,D):
        u=max(k+h+q,(k+h+q)/m)
        lines.append((c1-u*x,c2-u*y,u-g))
    lines+= [(F(i),F(j),F(r)) for i,j,r in [(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,-1,3*h),(-1,1,3*h)]]
    L=[];H=[];T=[]
    for p,v,r in lines:
        if v==0:T.append((p,r))
        else:(H if v>0 else L).append((p/abs(v),r/abs(v)))
    T.extend((i+j,u+v) for (i,u),(j,v)in product(L,H))
    return all(y>=0 for x,y in T if x==0) and max(y/x for x,y in T if x<0)<=min(y/x for x,y in T if x>0)
def actual(s,x,y,alpha,r):
    assert -1<=x<=1 and -1<=y<=1 and abs(x-y)<=F(3,2)
    p=a*x+b*s*y;t=-b*s*x+a*y
    N=[s+p,s+t,s-p-t,s+(p+t)*(3*s*s-2-g*g)/(2*(1-g*g))]
    return [(v*z)/(1+i*x+j*y)+r for (i,j),v,z in zip(D,N,alpha)]
def global_checks():
    # Cubics in s, affine on the weight square. Reconstruct cubic Bernstein
    # ordinates from samples at 0,1/3,2/3,1 on every subinterval.
    least=F(100)
    for x,y in product((-1,1),repeat=2):
        for j,(i,k) in enumerate(D):
            for n in range(32):
                for sign in [-1,1]:
                    def curve(s):
                        u=a*x+b*s*y;v=a*y-b*s*x
                        N=(s+u,s+v,s-u-v,s+(u+v)*(3*s*s-2-g*g)/(2-2*g*g))[j]
                        return (5+s)*(1+x*i+y*k)+sign*N
                    l,q1,q2,r=[curve(F(3*n+m,48)-1)for m in range(4)]
                    u=(27*q1-8*l-r)/6;v=(27*q2-l-8*r)/6
                    least=min(least,l,r,(2*u-v)/3,(2*v-u)/3)
    assert least>0
    at0=actual(F(0),F(1),F(1),[1]*4,0)[3]*(1+sum(D[3]))
    assert at0==-F(295,64) and abs(at0)>F(7,2)
    pairs=[]
    for s in (g,-g):
        for u,v in [(-s,-s),(-s,2*s),(2*s,-s)]:
            div=a*a+b*b*s*s
            x=(a*u-b*s*v)/div;y=(b*s*u+a*v)/div
            L=actual(s,x,y,[1]*4,0)
            pairs.append([j for j,z in enumerate(L)if z==0])
    for i,j in product(range(4),repeat=2):
        assert all(any(i in t and j in t for t in X)for X in (pairs[:3],pairs[3:]))
    return dict(signed_Bernstein_lower=least,outside_promise_D=at0,zero_support=pairs)
def run():
    out={};special=(1,1,-2)
    for i,j in product(range(-1,2),repeat=2):
        K=(i,j,-i-j);W,P=expand(K)
        assert (poly(P,q)>0)==(K==special)==upper_only(K)
        if K!=special:assert poly(P,q)<0
        out[str(K)]=dict(value=poly(P,q),min_p=[enclose(t,F(0),q)[0]for t in W])
    W,P=expand(special);E=lcm(*(x.denominator for x in P))
    coeff=[int(x*E)for x in P];N=gcd(*coeff);coeff=[x//N for x in coeff]
    assert min(coeff[1:])>0
    l=F('0.098');r=q
    for _ in range(80):
        v=(l+r)/2
        if poly(P,v)>0:r=v
        else:l=v
    n=l*10**21//1
    assert poly(P,F(n,10**21))<0<poly(P,F(n+1,10**21))
    # Solve first two equality rows using interval enclosures of Cramer numerators.
    M=[];B=[]
    for k,(p,t),(x,y) in zip(special,A,D):
        h0=scale((k+h,1,0,0),1/m if k>0 else F(1))
        M.append([sub(c(p),scale(h0,x)),sub(c(t),scale(h0,y))]);B.append(sub(h0,c(g)))
    X=det((B[0],M[0][1]),(B[1],M[1][1]));Y=det((M[0][0],B[0]),(M[1][0],B[1]))
    def span(p):
        L,U=enclose(p,l,r);J,K=enclose(W[2],l,r)
        assert min(L,J)>0
        return L/K,U/J
    x0,y0=span(X),span(Y)
    for x,y in product(x0,y0):
        u=actual(g,x,y,[1]*4,0)[3]
        assert -F('1.5')<u<-F('1.402')
    low=actual(-g,F('.874'),F('.721'),[1]*4,F('.097'))
    high=actual(g,F('.72077'),F('.87343'),[m,m,1,1],-q)
    assert tuple(map(round,low))==tuple(map(round,high))==(1,1,-2,-2)
    old=json.loads(Path('Sharp36.json').read_text());assert old['polynomial']==coeff
    assert old['scaled_nm']==[n,n+1]
    counts={};un=[]
    for k,lbl in old['lookup'].items():
        counts[lbl]=counts.get(lbl,0)+1
        if lbl in ['pass','reject']:
            assert (sum(map(int,k.split(',')))<=0)==(lbl=='pass')
        else:un.append(k)
    assert len(old['lookup'])==441 and len(un)==175
    result=dict(globe=global_checks(),error=err,checks=out,P=coeff,nm_times_1e18=[n,n+1],root_xy=[x0,y0],
                previous=counts,low=low,high=high)
    Path('Sum37.json').write_text(json.dumps(result,default=str,indent=1))
    print('PASS',counts,'root bounds',n,n+1,'error bound',float(err))
if __name__=='__main__':run()
