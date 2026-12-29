"""Top-level offline recheck. All integer/rational. No LP imports."""
import json,csv
from pathlib import Path
from math import comb,prod
from fractions import Fraction as Q
import VerifyLine as L, VerifySquare as S, VerifyCells
home=Path(__file__).resolve().parent
def cubic():
    def legal(a,b):
        return (a==0 and b==1 or b==m and a==m-1 or
                (0<a<b<m and ok(a,b) and ok(a-1,b-1)))
    def shortest(M,test):
        paths=[(0,)]
        for j in range(1,M+1):
            paths.append(min((paths[i]+(j,) for i in range(j) if test(i,j)),key=len))
        return paths[-1]
    count=0
    for m in range(3,129):
        M=m-1
        def ok(a,b):return M*(a+b-1)**2<=4*(M-1)*a*b
        A=shortest(M,ok);B=shortest(m,legal)
        C=sorted({0,m}|{i+(2*i<=M) for i in A})
        assert len(A)+1<=len(B)<=len(C)<=len(A)+2
        assert all(legal(a,b) for a,b in zip(C,C[1:]))
        if m>48:continue
        for l in range(1,32):
            x=Q(l,32)
            bion=[comb(m,i)*x**i*(1-x)**(m-i) for i in range(m+1)]
            b=lambda k:sum(w*i**k for i,w in enumerate(bion))
            r=(b(3)-m*b(2))/(b(2)-m*b(1));V=m*(m-1)*x*(1-x)
            assert r==1+(m-2)*x
            a,c=next((i,j) for i,j in zip(B[1:-1],B[2:-1]) if i<=r<=j)
            u=V*(c-r)/((c-a)*a*(m-a));v=V*(r-a)/((c-a)*c*(m-c))
            e=(m*x-a*u-c*v)/m
            T=[0,a,c,m];W=[1-u-v-e,u,v,e]
            assert min(W)>=0
            for j,t in zip(T,W):
                I=[k for k in T if k!=j]
                assert t*prod(j-y for y in I)==sum(w*prod(h-y for y in I) for h,w in enumerate(bion))
            count+=1
    print('cubic recheck 3..128, exact four-weight comparisons',count)
def auditspan():
    count=0
    for m in range(4,21):
        for a,b,c in L.combinations(range(m+1),3):
            x=Q(a+c,2*m);V=m*x*(1-x);d=m*x-b;R=Q(c-a,2)
            U=L.ordinary(m,(a,b,b,c),1)
            E=sum(t*x**i for i,t in enumerate(U))
            gap=(3*V+Q(3,2)-R*R)*(V+d*d)-E
            assert gap==2*V*(d+x-Q(1,2))**2+8*V*x*(1-x)+Q(3,2)*d*d and gap>0
            count+=1
    print('strict three-point identity',count)
def summary():
    from Design63 import lower,universal,path,locate_weights,proposed
    L0={r['m']:len(r['opt']) for r in json.loads((home/'small.json').read_bytes())}
    G={int(k):v for k,v in json.loads((home/'finite.json').read_bytes()).items()}
    assert list(range(21,69))==sorted(k for k in G if k<=68)
    for k in range(21,69):assert G[k]==proposed(k)
    rows=list(csv.reader((home/'bounds.csv').read_text().splitlines()))[1:]
    assert len(rows)==61
    for k,row in enumerate(rows,4):
        q,N,a,b=map(int,row);n=q+4;assert (q,N)==(k,(n+1)**2)
        lo=sum(L0[i] if i<=20 else lower(i) for i in range(5,n+1))
        hi=sum(L0[i] if i<=20 else len(G[i]) for i in range(5,n+1))
        assert a==30-2*n+2*lo-2*(q==4)
        assert b==(70 if q==4 else 29-n+2*hi)
    print('lower/upper for squares q=4..64 PASS, last',rows[-1])
    for m in (300000,300001,1000000,10000000,100000000):
        Y=universal(m)
        assert Y==sorted(set(Y)) and Y[0]==0 and Y[-1]==m
        if m>300000:
            G=path(m,16);assert set(G)<=set(Y)
            a=next(i for i in G if i>=100000);b=next(i for i in reversed(G) if i<=m-100000)
            assert 100000<=a<=100548 and 100000<=m-b<=100548
            Z=sorted({k for k in Y if k<=a or k>=b}|{i for i in G if a<i<b})
        else:a=m;b=m;Z=Y
        for i,j in zip(Z,Z[1:]):
            d=j-i
            if i<a or i>=b:
                t=i if i<a else j
                assert d==1 or 4*m*d*d<=t*(m-t)
            else:assert m*d*d<=3*i*(m-i)
        for x in [Q(1,2),Q(1,7),Q(5,9),Q(7,2*m)]:
            W=locate_weights(m,x,Y)
            assert set(W)<=set(Y) and min(W.values())>=0
            assert all(sum(comb(i,k)*v for i,v in W.items())==comb(m,k)*x**k for k in range(5))
        print('universal schedule',m,'lower',lower(m),'read',len(Y))
if __name__=='__main__':
    assert __debug__
    cubic();auditspan()
    L.examples();L.small();L.practical()
    VerifyCells.run();S.run();summary()
    print('PASS 63')
