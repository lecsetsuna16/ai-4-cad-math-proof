"""Transverse intersections in the actually decoded nets. Search is separate from interval proof."""
from Codec52 import point,do
from Shell52 import address,domain,a,b
from fractions import Fraction as F
from math import comb
from itertools import product
def inv(A):
    L=[u[:]+[F(i==j) for j in range(3)] for i,u in enumerate(A)]
    for i in range(3):
        j=max(range(i,3),key=lambda j:abs(L[j][i]));L[i],L[j]=L[j],L[i]
        c=L[i][i];L[i]=[x/c for x in L[i]]
        for j in range(3):
            if i!=j:
                d=L[j][i];L[j]=[x-d*y for x,y in zip(L[j],L[i])]
    return [r[3:] for r in L]
def bern(n,t):return [comb(n,i)*(1-t)**(n-i)*t**i for i in range(n+1)]
def db(n,t):
    z=[F(0)]+bern(n-1,t)+[F(0)]
    return [n*(x-y) for x,y in zip(z,z[1:])]
def center(H,u,v):
    A=bern(7,u);B=bern(5,v)
    return [[sum(x*y*z for x,y,z in zip([r for r in p for s in q],q*8,row)) for row in zip(*H)] for p,q in [(A,B),(db(7,u),B),(A,db(5,v))]]
def cross(x,y):
    return [u*y[3]-v*x[3] for u,v in zip(x[:3],y[:3])]
def at(C,t,u):
    A,X,_=center(C[0],u[0],t)
    B,Y,Z=center(C[1],u[1],u[2])
    return cross(A,B),list(map(list,zip(cross(X,B),cross(A,Y),cross(A,Z))))
def mul(M,v):return [sum(x*y for x,y in zip(r,v)) for r in M]
def norm(M):return max(sum(map(abs,r)) for r in M)
def verify(C,t,u,r):
    for sign,(x,y,s) in zip((1,-1),[(u[0],t,0),(u[1],u[2],r)]):
        assert r<x<1-r and s<y<1-s
        x1,y1=domain(sign,x-r,y-s);x2,y2=domain(sign,x+r,y+s)
        assert max(0,x1,-x2)**2+max(0,y1,-y2)**2>a*a
        assert max(x1*x1,x2*x2)+max(y1*y1,y2*y2)<b*b
    P,J=at(C,t,u);B=inv(J)
    assert [mul(B,v) for v in zip(*J)]==[[int(i==j) for j in range(3)] for i in range(3)]
    E=max(map(abs,mul(B,P)))
    A=max(abs(k) for x,y in product(*C) for k in cross(x,y))
    # Bernstein controls of cleared difference. Restrict v=t via convex combinations.
    M=4*7*7*A
    R=9*r*norm(B)*M
    assert R<1 and E+r*R<r and min(w[-1] for f in C for w in f)>0
    return dict(fixed_v=t,center=u,radius=r,defect=E,lipschitz=R,cross_max=A,xyz_center=point(C[0],u[0],t))
def search(C):
    for y in map(F,['0','-1/4','1/4','-1/2','1/2']):
        last=None
        for x in (F(j,16) for j in range(-14,15)):
            if not a*a<x*x+y*y<b*b:last=None;continue
            l,t=address(1,x,y);h,k=address(-1,x,y)
            w=point(C[0],l,t)[0]-point(C[1],h,k)[0]
            if last is not None and last*w<=0:
                u=[l,h,k]
                try:
                    for _ in range(8):
                        p,J=at(C,t,u);z=mul(inv(J),p)
                        u=[F(round((x-y)*2**53),2**53) for x,y in zip(u,z)]
                    return verify(C,t,u,F(1,2**36))
                except (ZeroDivisionError,AssertionError):pass
            last=w
    raise ValueError('search inconclusive')
def cases():
    rows=[]
    for kind,n in [('source',20),('both',16)]:
        C=[];do(kind,n,2**22,False,True,C)
        q=search(C)
        print(kind,n,tuple(map(float,q['center'])),float(q['defect']),float(q['lipschitz']))
        rows.append(dict(mode=kind,places=n,translated=2**22,decoded_local=C,proof=q))
    return rows
if __name__=='__main__':cases()
