"""Static field-level tests. No torch, OCC, third-party training code, or model parameters."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,struct,sys,hashlib
def check_files(directory):
    root=Path(directory);content=(root/'SOURCE-BLOBS.txt').read_text('utf-8-sig')
    assert content.splitlines()[0].endswith('14b438d3f12158c2fba28d835cdddc7376d11936')
    records=[]
    for line in content.splitlines()[1:]:
        h,k=line.split()
        b=(root/'source'/k).read_bytes()
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h
        records.append([k,h,len(b.splitlines())])
    h=hashlib.sha256((root/'2411.10848v1.pdf').read_bytes()).hexdigest()
    assert h=='d253e4486eff90814f09ad4fb09fc8384be0ca801f9e88ee0f3cee5f75421a54' and len(records)==14
    print('fixed PDF and 14 blob identifiers checked')
def B(r,t):
    # Blossom of the two spans: linear knot insertion between the interior controls.
    if t<=r:
        y=t/r
        return [(1-y)**2,2*y*(1-y)+(1-r)*y*y,r*y*y,F(0)]
    y=(t-r)/(1-r)
    return [F(0),(1-r)*(1-y)**2, r*(1-y)**2+2*y*(1-y),y*y]
def raw(inner=False,W=F(3,4),h=8):
    return [[(F(i),F(j),F((h if j==2 else 8)if i==1 and (not inner or j in [1,2])else 0,1000),W if i==1 else F(1))
               for j in range(4)]for i in range(4)]
def val(P,r,s,u,v):
    R=[(a*b*w,x,y,z)for a,row in zip(B(r,u),P)for b,(x,y,z,w)in zip(B(s,v),row)]
    h=sum(t[0]for t in R)
    return tuple(sum(t[0]*t[k]for t in R)/h for k in (1,2,3))
def norms(P):
    l=[min(p[k]for row in P for p in row)for k in range(3)]
    h=[max(p[k]for row in P for p in row)for k in range(3)]
    d=max(x-y for x,y in zip(h,l));assert d>0
    return [[tuple((2*p[k]-l[k]-h[k])/d for k in range(3))+(2*p[3]-1,)for p in row]for row in P]
def f32(x):return struct.unpack('<f',struct.pack('<f',float(x)))[0]
def ctrl(P,local):
    T=norms(P)
    if local:T=norms([[p[:3]+((p[3]+1)/2,)for p in row]for row in T])
    return [(tuple(map(f32,T[i][j]))if i<4 and j<4 else (-1.,)*4)for i,j in product(range(10),repeat=2)]
def key(P,local):
    def k(x):return int(max(0,min(63,f32(f32(x+1)*63)/2)))
    return tuple(k(y)for row in ctrl(P,local)for y in row)
def padded(r):return (-1,)*3+(2*r-1,)+(1,)*3+(-1,)*3
def run():
    a,b=F(1,4),F(3,4);reports=[]
    for inner in (False,True):
        P=raw(inner)
        for local in (False,True):
            assert sum(t[-1]==-1 for t in ctrl(P,local))==84
            assert len(key(P,local))==400
        for r,s in [(a,b),(b,a)]:
            t=r/(1+r);assert t<r and B(r,t)[1]==1/(1+r)
            M=val(P,r,s,t,s)[2]*1000;assert M==({a:6,b:4}[r])
            # Every numerator and denominator transpose together.
            T=list(zip(*P))
            for u,v in product([F(0),a,b,F(1,3),t,F(1,2),F(1)],repeat=2):
                x=val(P,r,s,u,v)
                assert x==val(T,s,r,v,u)
                if inner and (u in (0,1)or v in (0,1)):assert x[2]==0
            assert sorted([padded(r),padded(s)])==[padded(a),padded(b)]
            reports.append([inner,r,s,t,M,int(r>s)])
    # Same ordered knots, weight and control box; 6-bit position keys coincide.
    P,R=raw(True,h=0),raw(True,h=8)
    for local in (False,True):
        assert key(P,local)==key(R,local)
        assert ctrl(P,local)!=ctrl(R,local)
    assert val(P,a,F(1,2),F(1,5),F(1,3))[2]*1000==4
    assert val(R,a,F(1,2),F(1,5),F(1,2))[2]*1000==6
    W,X=F(159,256),F(161,256)
    assert key(raw(W=W),True)==key(raw(W=X),True)
    assert 8*W/(W+F(3,8))<5<8*X/(X+F(3,8))
    # Codes change under raw positive common scaling but geometry is unchanged.
    A=raw(True);T=[[p[:3]+(p[3]/2,)for p in row]for row in A]
    assert key(A,True)!=key(T,True)
    assert val(A,a,b,F(1,5),b)==val(T,a,b,F(1,5),b)
    # Scale ambiguity in normalized arrays.
    T=[[tuple(2*x for x in p[:3])+(p[3],)for p in row]for row in A]
    assert ctrl(T,True)==ctrl(A,True)
    assert val(T,b,a,F(3,7),a)[2]*1000==8
    # One-sided trim information: same mother and corners; deleting a strip removes the maximum.
    assert B(a,F(1,2))[1]==F(1,3)
    # Four-tuples with w>1 are clipped for the quantized keys.
    assert f32(2**-26-1)==-1
    eps=2**-24
    assert f32(f32(1+eps)-1)==0 and f32(f32(1-1)+eps)==eps
    # Reference edge path: z=0 for both if only inner columns are raised.
    assert [1000*val(raw(),r,s,F(1,2),F(0))[2]for r,s in [(a,b),(b,a)]]==[F(24,11),F(120,31)]
    assert len(list(zip(range(5),range(3),range(3))))==3
    Path('Axis45.json').write_text(json.dumps(dict(peaks=reports,weightPair=[W,X],sameQuantized=True,
       padCount=84,commonScaleSame=True,scalePeaks=[4,8],floating=[0,eps]),default=str,indent=1))
    print('UV 6/4, transpose, inner-only 6/4, normalized scale, two 6-bit collisions and masks checked')
if __name__=='__main__':
    if len(sys.argv)>1:check_files(sys.argv[1])
    run()
