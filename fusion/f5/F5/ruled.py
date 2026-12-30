"""Optional exact atlas for one transverse off-centre U knot and a polynomial height channel."""
from algebra import *
from atlas import ONE,X,Y,tables
def ruled(base,P,ci,r,co,R):
    if ci!=co or len(base['U'])!=3 or len(base['V'])!=2:return None
    k=base['U'][1];a=k-ci[0]
    if not 0<a<r or 5*r>=3*R or (r+a)*(R-a)>4*(r-a)*(R+a):return None
    if not all(f[3]==ONE and f[0]==X and f[1]==Y and all(j==0 for i,j in f[2])for f in P.values()):return None
    n=max(1,max(deg(f[2])[0]for f in P.values()));out=[]
    for side,up in [(1,1),(-1,1),(-1,-1),(1,-1)]:
        # The local angular coordinate t always turns counter-clockwise.
        t=Y if side*up==1 else minus(ONE,Y)
        d=[];b=[];h=[]
        for radius in [r,R]:
            q=radius+side*a;u=times(prod2(t,t),(radius-side*a)/q)
            d.append(plus(ONE,u));b.append(times(minus(ONE,u),side*radius))
            h.append(times(t,2*radius*up/q))
        D=prod2(*d);L0=prod2(minus(ONE,X),d[1]);L1=prod2(X,d[0])
        U=plus(times(D,ci[0]),prod2(L0,b[0]),prod2(L1,b[1]))
        V0=times(D,ci[1]);V1=prod2(L0,h[0]);V2=prod2(L1,h[1])
        A=tables(U,n);B=tables(D,n)
        i=int(side>0)
        z=plus(*(times(prod2(A[u],B[n-u]),w)for (u,j),w in P[i,0][2].items()))
        comp=[prod2(w,B[n-1])for w in (U,V0,V1,V2)]+[z,B[n]]
        H=grid(comp,[Z,O,Z,O],n,4*n)
        assert min(x[-1]for x in H)>0
        out.append(dict(side=side,up=up,source=[i,0],coeff=H))
    return dict(status='exact_algebraic',kind='two_circle_ruled',degree=[n,4*n],cp=4*(n+1)*(4*n+1),
        center=ci,radii=[r,R],offset=a,radicands=[r*r-a*a,R*R-a*a],charts=out,position_um=0)
