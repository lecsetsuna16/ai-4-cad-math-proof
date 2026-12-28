"""Separate budget for connecting spatial endpoints directly on a fixed chart."""
from Trim50 import *
def hessian(B,P):
    # Weighted tensor patch in mm, degrees (2,2). All derivatives in ORIGINAL UV.
    c=dehom(P[0])
    H=[[(*sub(p[:3],scale(p[3],c)),p[3]) for p in P[i:i+3]] for i in range(0,9,3)]
    m=min(p[3] for p in P)
    R=sqrtq(max(n2(dehom(p)) for line in H for p in line))
    def D(L,i):
        if i==1:L=list(zip(*L))
        f=(len(L)-1)/(B[2*i+1]-B[2*i])
        X=[[scale(f,sub(y,x)) for x,y in zip(a,b)] for a,b in zip(L,L[1:])]
        return X if i==0 else list(zip(*X))
    def cap(L):
        return (sqrtq(max(n2(p[:3]) for z in L for p in z)),max(abs(p[3]) for z in L for p in z))
    a=[];d=[];upper=[]
    for i in range(2):
        u,v=cap(D(H,i));a.append((u+R*v)/m);d.append(v)
    for i,j in [(0,0),(0,1),(1,1)]:
        u,v=cap(D(D(H,i),j))
        upper.append(ceilq((u+R*v+a[i]*d[j]+a[j]*d[i])/m))
    return upper
def spatial(label,g):
    G,beta,info=limits(label,g)
    H=[(b,hessian(b,p)) for b,p in blocks(g)]
    results=[]
    for tol in TARGET:
        trees=[];tested=[];lifted=[]
        def rec(e,j,t,u):
            x,y=arc(e,j,t),arc(e,j,u)
            a,b=map(abs,sub(x,y))
            K=F(1001,1000)+local(info,x,y)[0]
            mx=max(U*a*a+2*W*a*b+V*b*b for Q,(U,W,V) in H if window(Q,x,y))
            s=1000*K*sag(e,x,y,G)[1]
            if s+125*mx<=tol:
                tested.append(s+125*mx);lifted.append(s);return '0'
            v=(t+u)/2
            return '1'+rec(e,j,t,v)+rec(e,j,v,u)
        for e in g['holes']:
            for j in range(4):trees.append(rec(e,j,F(0),F(1)))
        results.append(dict(tolerance=tol,n=len(tested),trees=trees,upper=ceilq(max(tested)),lift_only=ceilq(max(lifted))))
    return dict(H=H,plans=results)
TARGET=[F(5),F(1),F(1,5)]
