"""A deliberately distorted fixed chart for a scalar signal with three mixed
parameters. Exact rational certificates plus example replays. No CAD input."""
from fractions import Fraction as F
from itertools import product
from math import ceil
from pathlib import Path
import json
if not __debug__:raise RuntimeError('enable assertions')
G=F(1,10**7)
BOX=[(F(29,10),F(31,10)),(-F(1,100),F(1,100)),(F(19,10),F(21,10))]
CORNERS=list(product(*BOX))
LU,LV=F(313,100),F(211,100)
D=[(F(31,100),F(36,100),F(1,4),F(3,2)),
   (F(63,100),F(71,100),F(1,4),F(5,2)),
   (F(29,100),F(39,100),F(3,4),F(5,2))]
def row(u,v):return u,u*(u+v),v
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def det(a,b,c):
    return a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0])
def transfer(a,b,c):
    q=(1,2,1)
    m=det(a,b,c)
    assert m>0
    return tuple(d/m for d in (det(q,b,c),det(a,q,c),det(a,b,q)))
def anchors(l,h,v,k):
    return [row(l,v),row(h,v),((l+h)/2,l*h+v*(l+h)/2,v)]
# Multi-affine determinant on the product of the three row hulls.
vertices=list(product(*(anchors(*p)for p in D)))
K=max(sum(map(abs,transfer(*V)))for V in vertices)
m0=min(det(*V)for V in vertices)
assert len(vertices)==27 and m0>0
for x,y,z in CORNERS:
    for u,v in product((0,1),repeat=2):
        assert 0<x+(2*u+v)*y<=LU and 0<z+u*y<=LV
def plan():
    for p in range(10,20):
        n=2**p
        s=(7*n//8)*(3*n//8)
        h=F(42,100*s)
        for b in (30,32,34,36,38,40):
            for r in range(16,b+1):
                w=F(1,2**r)
                step=F(1,2**b)
                if step>=h:continue
                diam=K*(LU*(h+step)+LV*(w+step))
                if diam<F(98,100)*G:
                    return p,b,r,diam
    raise ValueError('no plan')
p,b,r,diam=plan()
N=2**p;m=N//16;C=6*m;W=14*m;S=C*W
w=F(1,2**r);h=F(42,100*S);unit=F(1,2**b)
assert m>=1 and w< F(1,16) and F(71,100)+h*C<F(3,4)
def loc(q):return round(q/unit)*unit
def chart(i,j):
    assert 0<=i<=N and 0<=j<=N
    k=max(0,min(j-m,C,15*m-j))
    L=F(29,100)+k*h;R=L+W*C*h
    u=(L*i/m if i<m else 1-(1-R)*(N-i)/m if i>15*m else L+(i-m)*C*h)
    # Each piece has positive slope. V increases from 0 to 1, U is
    # strictly increasing in i with both outer edges fixed.
    nodes=[(0,F(0)),(m,(F(1,4)-w/2)),(7*m,F(1,4)+w/2),
           (9*m,F(3,4)-w/2),(15*m,F(3,4)+w/2),(N,F(1))]
    for (j1,t),(j2,q) in zip(nodes,nodes[1:]):
        if j1<=j<=j2:
            assert t<q
            v=t+(q-t)*F(j-j1,j2-j1)
            return loc(u),loc(v)
def address(k,v):
    d,e=divmod(k,C)
    q=m+d,(m+e if v<F(1,2)else 15*m-e)
    u,vv=chart(*q)
    assert u==loc(F(29,100)+k*h) and abs(vv-v)<=w/2+unit/2 and vv>=u/4
    return q
limits=[]
for l,a,v,t in D:
    left=ceil((l-F(29,100))/h);right=(a-F(29,100))//h
    assert 0<=left<right<=S
    for k,lower in ((left,True),(right,False)):
        q=address(k,v)
        for z in CORNERS:assert (dot(row(*chart(*q)),z)<t if lower else dot(row(*chart(*q)),z)>t)
    limits.append((left,right))
def oracle_search(oracle):
    log={};packet=[]
    for (l,a,v,t),(left,right) in zip(D,limits):
        while right-left>1:
            k=(left+right)//2
            q=address(k,v)
            if q not in log:log[q]=oracle(*chart(*q))
            if log[q]<t:left=k
            else:right=k
        packet.append((left,right))
    saved={address(i,d[2]):log[address(i,d[2])] for lr,d in zip(packet,D)for i in lr if address(i,d[2]) in log}
    return len(log),saved
def receive(saved):
    A=[]
    for (l,a,v,t),(left,right) in zip(D,limits):
        for q,val in saved.items():
            i,j=q
            if v<F(1,2) and not m<=j<7*m:continue
            if v>F(1,2) and not 9*m<j<=15*m:continue
            k=(i-m)*C+(j-m if v<F(1,2)else 15*m-j)
            if not left<=k<=right:continue
            assert address(k,v)==q
            if val<t:left=max(left,k)
            else:right=min(right,k)
        assert right-left==1
        z=F(29,100)+F(left+right,2)*h
        assert l<=z<=a
        A.append(row(z,v))
    weights=transfer(*A)
    assert sum(map(abs,weights))<=K
    estimate=dot(weights,[r[-1] for r in D])
    if estimate+diam/2<=5:return 'pass'
    if estimate-diam/2>5:return 'fail'
    return 'review'
def main():
    # All dyadic identity grids through p=18. At half-integers the two
    # perturbations are negative for u>0, since 3u+2v<=4.5 implies u+v<=11/6.
    assert F(11,6)<F(19,10) and 38*G<F(1,2**18)
    good,bad=(3-2*G,F(0),F(2)),(3-38*G,20*G,F(2))
    assert dot((1,2,1),good)==5-2*G and dot((1,2,1),bad)==5+2*G
    cases=[good,bad]+CORNERS
    for j in range(-9,10):
        for q in (-2,-1,0,1,2):
            x=3+F(j,100);y=F(j,10000);z=5+q*G-x-2*y
            cases.append((x,y,z))
    budget=sum((r-l-1).bit_length()for l,r in limits)
    results=[]
    for a in cases:
        assert all(l<=x<=u for x,(l,u)in zip(a,BOX))
        calls,saved=oracle_search(lambda u,v:round(dot(row(u,v),a)))
        label=receive(saved);E=dot((1,2,1),a)
        assert calls<=budget and len(saved)<=6
        assert (label=='pass' and E<=5)or(label=='fail' and E>5)or(label=='review' and 5-G<E<5+G)
        results.append(dict(source=a,calls=calls,packet=[[*ij,val]for ij,val in saved.items()],label=label))
    ans=dict(p=p,b=b,r=r,compression=w/F(3,8),width=w,slope_U=F(42,100)*N/W,
             det_min=m0,K=K,diameter=diam,upper=budget,limits=limits,cases=results)
    print('PASS',p,b,r,'width',float(w),'min det',float(m0),'K',float(K),'diameter',float(diam),'upper',budget)
    print('cases',len(results),'observed',min(x['calls']for x in results),max(x['calls']for x in results),
          'packet<=',max(len(x['packet'])for x in results))
    Path(__file__).with_suffix('.json').write_text(json.dumps(ans,indent=1,default=str)+'\n',encoding='utf8')
if __name__=='__main__':main()
