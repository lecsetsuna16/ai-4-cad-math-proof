"""Recognize a tensor cubic hinge family by identities from supplied control rows."""
from exact import *
def locate(rec):
    assert rec['unit']=='um'
    p,q=rec['degree'];assert p==q and p in (3,4)
    chart=rec['chart']
    assert chart['kind']=='pair' and chart['loop']==[[0,0],[1,0],[1,1],[0,1]]
    g,h=[list(map(R,chart[key]))for key in ('left','right')]
    l=max(len(g),len(h))-1
    assert 1<=l<=3 and g[-1] and h[-1]
    for c,m in [(g,-1),(h,1)]:
        assert all(0<coeff(c,t)<1 for t in [O,Z])
        assert c[1]*m>0 and all(v*m>=0 for v in c[2:])
    U,V=[list(map(R,k))for k in rec['knots']]
    cuts=[];curves=[]
    for k,c,m in [(U,g,1),(V,h,-1)]:
        seq=sorted(set(k));assert seq[0]==0 and seq[-1]==1 and k==knots(seq,p,2)
        cuts.append(seq[1:-1])
        for t in seq[1:-1]:
            a=[c[0]+m*(2*t-1)]+c[1:]
            assert all(0<coeff(a,u)<1 for u in [Z,O])
            curves.append((m,a))
    H=[[tuple(map(R,b))for b in row]for row in rec['H']]
    assert len(H)==len(U)-p-1 and all(len(a)==len(V)-q-1 for a in H)
    assert all(len(b)==4 and b[3]>0 for a in H for b in a)
    w=H[-1][-1][3]-1
    assert w>=0 and (w==0 or p==4)
    def ctrl(u,v):
        a=basis(U,p,u);b=basis(V,q,v)
        return sum(a[i]*b[j]*H[i][j][2]for i,j in product(range(len(a)),range(len(b))))-(u**3+v**3)*(1+w*u*v)
    def vec(k,t):return [O]+[max(Z,t-r)**3 for r in k]
    A,B=cuts
    x=[Z]+A[1:]+[O] if A else [Z];y=[Z]+B[1:]+[O] if B else [Z]
    M=solve([vec(A,u) for u in x],[[ctrl(u,v)for v in y]for u in x])
    C=list(zip(*solve([vec(B,v) for v in y],list(zip(*M)))))
    assert C[0][0]==0
    def exact(u,v):
        d=1+w*u*v;a=vec(A,u);b=vec(B,v)
        inc=sum(a[i]*b[j]*C[i][j]for i in range(len(a))for j in range(len(b)))
        return L*u*d,L*v*d,(u**3+v**3)*d+inc,d
    assert H==tensor(U,V,p,q,exact)
    terms=[]
    for i,j in product(range(len(A)+1),range(len(B)+1)):
        if C[i][j]:
            pos=([i-1]if i else [])+([len(A)+j-1]if j else [])
            terms.append((pos,C[i][j]/8**len(pos)))
    assert {i for ix,a in terms for i in ix}==set(range(len(curves))) and len(curves)>0
    r=max([5 if w else 3]+[3*len(ix)for ix,a in terms])
    return dict(curves=curves,terms=terms,w=w,degree=(r,l*r),g=g,h=h)
