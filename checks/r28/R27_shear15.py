"""Independent p=15 chart and receiver for the synthetic R27 example B.
Python 3.11+, standard library, assertions enabled. Usage:
python -B R27_shear15.py path/to/Truth-27.json
No project imports. The only input file supplies offline test cases.
"""
from fractions import Fraction as F
from math import lcm
from itertools import combinations
from functools import lru_cache
from pathlib import Path
import json,sys
if not __debug__:raise RuntimeError("enable assertions")
N=32768; B=1<<34; G=F(1,10**7); Y=F(1,100)
K=13; R=6; lam=F(R,K); mu=F(2,5); beta=F(1,8000)
step=F(1,N); pad=F(R,N); s=F(3636,10**7)
I=N//32; C1=(2**16-2)//K; C2=N-3*I-C1
bands=[(I,C1,F(1,10)),(2*I+C1,C2,F(9,10))]
Hk=[(F(0),F(0))]
for i,n,c in bands:Hk.extend([(F(i,N),c-s),(F(i+n,N),c+s)])
Hk.append((F(1),F(1)))
def H(z):
    pts=Hk
    for (a,b),(c,d) in zip(pts,pts[1:]):
        if a<=z<=c:return b+(z-a)*(d-b)/(c-a)
    raise ValueError(z)
def pt(z,w,t):return (z-t*w,z+(1-t)*w)
def det(a,b):return a[0]*b[1]-a[1]*b[0]
def differences(p):
    x,y,z=p
    return [(a[0]-x[0],a[1]-x[1])for a in (y,z)]
def mat(uv,xy):
    a,b=differences(uv); c,d=differences(xy)
    return [((c[i]*b[1]-d[i]*a[1])/det(a,b),
             (d[i]*a[0]-c[i]*b[0])/det(a,b)) for i in range(2)]
def norm(A):return max(abs(a)+abs(b) for a,b in A)
def chart():
    # Central strip split at every knot. Fan its two outer chains to the
    # two unused corners, keeping the entire boundary pointwise fixed.
    zs=sorted(set([a for a,b in Hk]+[pad,1-pad]))
    src=[];dst=[]
    for z in zs:
        h=min(z,1-z,pad)
        src.append([pt(z,q,lam) for q in (-h,h)])
        dst.append([pt(H(z),q,mu) for q in (-beta*h,beta*h)])
    def cells(ch):
        for (a,b),(c,d) in zip(ch,ch[1:]):
            yield (a,c,d)
            yield (a,d,b)
            yield (c,a,(F(1),F(0)))
            yield (b,d,(F(0),F(1)))
    atlas=[]; L=J=area=areat=F(0)
    for a,b in zip(cells(src),cells(dst)):
        for (x,y),(u,v) in zip(a,b):
            assert 0<=x<=1 and 0<=y<=1 and 0<=u<=1 and 0<=v<=1
            if min(x,y,1-x,1-y)==0: assert (x,y)==(u,v)
        da=det(*differences(a));db=det(*differences(b))
        if da==0:
            assert db==0 and len(set(a))==len(set(b))==2
            continue
        assert da>0 and db>0
        area+=da/2;areat+=db/2
        L=max(L,norm(mat(a,b)));J=max(J,norm(mat(b,a)))
        atlas.append((a,b))
    assert area==areat==1
    return atlas,L,J
def field(S):return 2*S*(1-S)
def bounds():
    result=[]
    for i,n,c in bands:
        l=c-s;r=c+s;t=5*c
        amin=min(field(l),field(r))
        bound=5*s/amin
        maxstep=(5+2*bound)/amin*2*s/(K*n)
        d=beta*pad
        err=((F(1,10)+Y*(r+mu*d)+2*mu*Y)*d+F(262,100)/B)/amin
        alo=1/(2*(1-l))-mu*d/amin;ahi=1/(2*(1-r))+mu*d/amin
        assert l-mu*d-F(1,2*B)>0 and r+mu*d+F(1,2*B)<1
        assert l-(1-mu)*d-F(1,2*B)>(r+mu*d+F(1,2*B))/4
        assert r+(1-mu)*d+F(1,2*B)<1 and amin>0 and 5>2*bound
        assert i>=I and i+n<=N-I and pad<F(I,N)<F(1,2)
        assert (r-l)/(K*n)>F(1,B)
        result.append((maxstep,err,alo,ahi,5*s/max(field(l),field(r))))
    a,b=result
    gain=b[2]-max(F(0),a[3])
    guard=a[1]+b[1]+G/1000
    assert gain>0 and a[4]>Y and b[4]>Y+guard
    rho=(a[0]+b[0]+guard+a[1]+b[1])/gain
    return result,gain,guard,rho
def m_at(band,k):
    i,n,c=bands[band];z=c-s+2*s*F(k,K*n)
    assert 0<=k<=K*n
    return 5*(z-c)/field(z)
def floor_idx(band,m):
    lo=0;hi=bands[band][1]*K
    assert m_at(band,lo)<=m<m_at(band,hi)
    while hi-lo>1:
        mid=(lo+hi)//2
        if m_at(band,mid)<=m:lo=mid
        else:hi=mid
    return lo
def address(band,k):
    # 6*(-2) == 1 mod 13. Use the centered row offset with the required phase.
    i0,n,c=bands[band];d=((-2*k+R)%K)-R
    i=i0+(k-R*d)//K
    j=i+d
    assert 0<i<N and 0<j<N and (i-i0)*K+R*d==k
    return i,j
def loc(i,j):
    z=F((K-R)*i+R*j,N*K);w=F(j-i,N)
    assert abs(w)<=min(z,1-z,pad)
    a,b=pt(H(z),beta*w,mu)
    u,v=F(round(a*B),B),F(round(b*B),B)
    assert 0<u<1 and u/4<=v<1
    return u,v
def query(oracle,guard):
    n=bands[0][1]*K
    l0=floor_idx(0,-Y);r0=floor_idx(0,Y)+1
    assert r0-l0<=n and n<=2**16
    memo={}
    def key(j):return -Y if j==l0 else Y if j==r0 else m_at(0,j)
    def pay(h,j):
        q=address(h,j)
        if q not in memo:memo[q]=oracle(*q)
        return memo[q]>5*bands[h][2]
    l,r=l0,r0
    while r-l>1:
        m=(l+r)//2
        if pay(0,m):r=m
        else:l=m
    a=floor_idx(1,key(l)-guard);b=floor_idx(1,key(r)+guard)+1
    low=pay(1,a);high=pay(1,b)
    assert not(low and not high)
    label='fail' if low else 'pass' if not high else 'review'
    qs=[address(0,j)for j in (l,r) if l0<j<r0]+[address(1,a),address(1,b)]
    assert len(memo)<=18
    return label,len(memo),[(i,j,memo[i,j])for i,j in qs]
def cross(x,y):
    return (x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def polygon(packet):
    # Re-check each decision by the common three-variable feasible polytope.
    cuts=[((10,0,0),31),((-10,0,0),-29),((0,100,0),1),((0,-100,0),1),((0,0,10),21),((0,0,-10),-19)]
    for i,j,t in packet:
        u,v=loc(i,j);a=(u,u*(u+v),v)
        d=lcm(2,*(x.denominator for x in a))
        for sign in (-1,1):cuts.append((tuple(int(sign*d*w)for w in a),d*sign*t+d//2))
    values=[]
    for (a,A),(b,C),(c,D) in combinations(cuts,3):
        x,y,z=cross(b,c),cross(c,a),cross(a,b);d=dot(a,x)
        if d==0:continue
        p=[A*r+C*s+D*t for r,s,t in zip(x,y,z)]
        if d<0:p=[-r for r in p];d=-d
        if all(dot(w,p)<=d*v for w,v in cuts):values.append(F(dot(p,(1,2,1)),d))
    return min(values),max(values)
def main():
    atlas,L,J=chart()
    spec,gain,guard,rho=bounds()
    print('chart',len(atlas),'forward/inverse',float(L),float(J),'gain',float(gain),'radius',float(rho))
    print('bands',[[float(x)for x in band]for band in spec])
    assert L<=10000 and J<=10000 and rho<G
    out=dict(triangles=len(atlas),L=L,J=J,bands=spec,gain=gain,guard=guard,rho=rho,history=[])
    data=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))
    for name in ['B','holdout']:
        cases=data[name];counts=[]
        for ix,case in enumerate(cases):
            truth=list(map(F,case))
            def oracle(i,j):
                u,v=loc(i,j)
                return round(dot(truth,[u,u*(u+v),v]))
            label,n,pack=query(oracle,guard);counts.append(n)
            lo,hi=polygon(pack)
            E=dot((1,2,1),truth)
            assert lo<=E<=hi
            assert (label=='pass' and hi<=5) or (label=='fail' and lo>5) or (label=='review' and 5-G<lo<=hi<5+G)
            out['history'].append(dict(set=name,index=ix,label=label,queries=n,packet=pack,lo=lo,hi=hi))
        print(name,len(cases),'calls',min(counts),max(counts),sum(counts))
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,default=str,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':main()
