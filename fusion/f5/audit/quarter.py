"""Alternative rational C1 annulus lift. See Audit.md section 4.
python -B audit/quarter.py [new-output.json] after extracting the public f5 folder.
Generates all four control nets and proves the fixed-degree identities at exact nodes.
"""
from independent import Q,Z,O,seq,blend,basis,ev,src_at,base,DIR,product,samples,json,Path
from functools import lru_cache
import sys
if not __debug__:raise RuntimeError("Assertions required")
def nodes(n):
    return [Q(i,n)for i in range(n+1)]
@lru_cache(None)
def inv(n):
    M=[list(basis(n,x))+[Q(i==j)for j in range(n+1)]for i,x in enumerate(nodes(n))]
    for i in range(n+1):
        assert M[i][i]
        M[i]=[v/M[i][i] for v in M[i]]
        for j in range(n+1):
            if i!=j:
                f=M[j][i]
                M[j]=[u-f*v for u,v in zip(M[j],M[i])]
    return [row[n+1:] for row in M]
def angular(j,t):
    # Alternating half-angle vectors: reverse and swap coordinates on odd pieces.
    a=1-t if j%2 else t
    X=1-a*a/4;Y=a-a*a/4
    if j%2:X,Y=Y,X
    if j>=2:X,Y=-Y,X
    return X*X-Y*Y,2*X*Y,X*X+Y*Y
def test(k):
    f=k+'.json'
    src=json.loads((DIR/'inputs'/f).read_bytes())
    data=json.loads((DIR/'certs'/f).read_bytes())
    m=base(src,data);n=sum(src['degree']);d=4*n
    ((cx,cy),r),((dx,dy),R)=data['B']['circles']
    cx,cy,dx,dy,r,R=seq([cx,cy,dx,dy,r,R])
    assert R>r>0 and (R-r)**2>(cx-dx)**2+(cy-dy)**2
    P=[];count=0
    for j,a in enumerate(data['B']['atlas'][0]['patches']):
        C,box=m[tuple(a['source'])]
        def field(s,t):
            U,V,W=angular(j,t)
            assert U*U+V*V==W*W and W>0
            rad=(R-r)*s+r
            return tuple(W**n*z for z in src_at(C,box,cx+s*(dx-cx)+rad*U/W,cy+s*(dy-cy)+rad*V/W))
        vals=[[field(s,t)for t in nodes(d)]for s in nodes(n)]
        tmp=[[blend(row,c)for c in inv(d)]for row in vals]
        ctrl=[[blend(col,c)for col in zip(*tmp)]for c in inv(n)]
        assert all(pt[3]>0 for row in ctrl for pt in row)
        for s,t in product(samples(n),samples(d)):
            assert ev(ctrl,s,t)==field(s,t)
            count+=1
        P.append(ctrl)
    for l,h in zip(P,P[1:]+P[:1]):
        for row,nextrow in zip(l,h):
            assert row[-1]==nextrow[0] and all(x+y==2*z for x,y,z in zip(row[-2],nextrow[1],row[-1]))
    print(k,'degree',(n,d),'old',data['B']['atlas'][1]['cp'],'new',count,'exact, positive, 4 homogeneous C1 seams PASS')
    return dict(degree=[n,d],unit='mm',H=P,circles=data['B']['circles'],record_count=count)
if __name__=='__main__':
    q={k:test(k)for k in ['ring','eccentric','center']}
    if len(sys.argv)>1:
        with Path(sys.argv[1]).open('x',encoding='utf8')as f: json.dump(q,f,default=str,separators=(',',':'))
