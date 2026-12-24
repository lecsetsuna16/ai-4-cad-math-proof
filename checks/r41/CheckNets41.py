"""No generator imports. Verify rational homogeneous identities on complete knot rectangles."""
from fractions import Fraction as F
from math import lcm
from functools import lru_cache
import json,gzip
from pathlib import Path
if not __debug__:raise RuntimeError
@lru_cache(None)
def basis(U,p,x):
    assert U[p]<=x<=U[-p-1]
    j=next(i for i in range(p,len(U)-1-p)if U[i]<U[i+1] and U[i]<=x<=U[i+1])
    B={j:F(1)}
    for k in range(1,p+1):
        C={}
        for i,t in B.items():
            v=t*(x-U[i])/(U[i+k]-U[i])
            C[i]=C.get(i,0)+v;C[i-1]=C.get(i-1,0)+t-v
        B=C
    d=lcm(*(q.denominator for q in B.values()))
    assert sum(B.values())==1 and min(B.values())>=0
    return [(i,int(b*d)) for i,b in B.items()if b],d
def at(H,U,V,p,q,s,t,d):
    R,a=basis(U,p,s);S,b=basis(V,q,t)
    v=[0]*4
    for i,x in R:
        for j,y in S:
            for k,r in enumerate(H[i][j]):v[k]+=x*y*r
    return [F(x,d*a*b)for x in v]
def circle(x):
    sign=1
    if x>1:x-=2;sign=-1
    if x>1:x-=2;sign=1
    return sign*(1-x*x),sign*(2*x),1+x*x
def shape(key,s,t):
    if key.startswith('saddle'):
        a=s+int(key[-1])*F(3,500)*max(0,1-(16*s-34)**2)**3
        return [a,t,a*t/100,F(1)]
    x,y,a=circle(s);u,v,b=circle(t)
    assert x*x+y*y==a*a and u*u+v*v==b*b
    C=F(1);d=F(0)
    if key.startswith('w') and key!='wave':
        w=F(key[1:]);g=(max(0,1-(min(s,4-s)*4)**2)*max(0,1-(8*t-9)**2))**3
        C=1+(w-1)*g;d=2+5*w*g/C
    if key=='wave':
        def wave(r):
            x=2*r;k=x//1
            return (1 if k%2==0 else -1)*(1-(2*(x-k)-1)**2)
        d=F(47,10)+F(2,5)*(wave(s)+wave(t))
    if key=='constant':d=F(9,2)
    r=1+d/1000
    return [C*x*(4*b+r*u),C*y*(4*b+r*u),C*a*r*v,C*a*b]
def check():
    obj=json.loads(gzip.decompress(Path('Surfaces41.json.gz').read_bytes()))
    total=tests=0;out={}
    assert set(obj['nets'])=={'saddle0','saddle1','torus','wave','constant','w1','w37/27','w37/18','w259/81','w4'}
    for name,M in obj['nets'].items():
        H=M['H'];U,V=[tuple(map(F,r))for r in M['knots']];p,q=M['degrees'];d=M['divisor']
        assert d>0 and all(z[-1]>=d for row in H for z in row)
        assert len(H)==len(U)-p-1 and all(len(row)==len(V)-q-1 for row in H)
        if name.startswith('saddle'):
            assert (p,q)==(6,1);X=list(map(F,[0,'33/16','35/16',4]));Y=[0,2]
        elif name in ('wave','constant'):
            assert (p,q)==(4,4);X=[F(i,2)for i in range(9)];Y=[F(i,2)for i in range(-2,4)]
        else:
            assert (p,q)==(8,8)
            X=list(map(F,[0,'1/4',1,2,3,'15/4',4]));Y=list(map(F,[-1,0,1,'9/8','5/4','3/2']))
        for K,T,r in [(U,X,p),(V,Y,q)]:
            assert list(K)==[T[0]]+sum(([x]*r for x in T),[])+[T[-1]]
        for l,r in zip(X,X[1:]):
            for a,b in zip(Y,Y[1:]):
                total+=1
                for i in range(p+1):
                    s=l+(r-l)*F(i,p)
                    for j in range(q+1):
                        t=a+(b-a)*F(j,q)
                        assert at(H,U,V,p,q,s,t,d)==shape(name,s,t)
                        tests+=1
        if not name.startswith('saddle'):assert H[0]==H[-1]
        out[name]=[len(H),len(H[0]),(len(X)-1)*(len(Y)-1),str(min(F(x[3],d)for line in H for x in line))]
    assert obj['nets']['saddle0']['knots']==obj['nets']['saddle1']['knots']
    high=F(0);inside=0
    for i in range(17):
        for j in range(17):
            x,y=F(i,4),F(j,8)
            assert shape('saddle0',x,y)==shape('saddle1',x,y)
            inside+=all((x-c)**2+(y-1)**2>=F(1,16) for c in [F(1,2),F(7,2)])
    print(total,'spans',tests,'homogeneous checks',inside,'of 289 retained',flush=True)
    Path('Nets41.json').write_text(json.dumps(dict(rectangles=total,values=tests,saddle_retained=inside,nets=out),indent=1),encoding='utf8')
if __name__=='__main__':check()
