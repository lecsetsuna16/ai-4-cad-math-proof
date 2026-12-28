"""Exact checker for two seven-site brackets. Standard library only. Run next to data."""
from fractions import Fraction as Q
import math, json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
import CheckNets45 as N, Verify45 as V
if not __debug__:raise RuntimeError("need assertions enabled")
def generate(key,h):
    # Construct actual poles independently. Units of delta are micrometres.
    a=Q(0); b=Q(1,2)-Q(1,10**13)
    q=(Q(0),Q(50086037 if key=="A" else 50148687,10**8))
    s=S[1]
    def info(u,v):
        D=1+b*v
        row0=(1-u)**2*(D-(1-v)**2)
        L=2*row0-D+(1-u)**2*(1-v)**2+(u*v)**2*(1+b)
        return D,L,2*b*v-u*u-v*v
    D,L,J=info(*s);T=10**16
    Z=25*D*D-2*(h*L)**2
    c=5*D+J+h*L-Q(math.isqrt((Z*T*T)//1),T)
    delta=[];net=[]
    for i in range(3):
        for j in range(3):
            x,y=Q(i,2),Q(j,2)
            w=1+b*y
            off=0
            if (i,j) not in [(0,0),(2,2)]:
                off=h if i==0 else -h
                delta.append([off]*3)
            xx=4000*x*w
            yy=2000*(y+b*(j==2))
            zz=80*x*(y+b*(j==2))+5*w+2*b*y-(i==2)-(j==2)-c
            net.append([*[(r+w*off)/1000 for r in [xx,yy,zz]],w])
    R=dict(a=a,b=b,c=c,net=net,delta=delta,err=Q(35,8)-7+(4+c)/(1+b))
    return dict(h=h,site=q,source=R)
def replay(key,lo,hi):
    tr=V.load(key+'safe')
    assert Q(tr["t"])==Q(1,100) and Q(tr["h"])==Q(tr["g"])==lo
    stats=V.check(tr,S)
    F=generate(key,hi)
    f=Path(key+'-net46.json')
    if not f.exists():f.write_text(json.dumps(F,default=str,indent=2),encoding="utf8")
    assert json.loads(f.read_bytes())==json.loads(json.dumps(F,default=str))
    A=F["source"];q=F["site"];C=N.source(A,hi,True)
    assert all(abs(t)==hi for d in A["delta"] for t in d)
    assert N.keep(*q)
    m=max(N.s2(C,p) for p in S)
    v=N.s2(C,q)
    assert m<=25 and v>Q(501,100)**2
    assert m==N.s2(C,S[1])
    print(key,'nm',1000*lo,'to',1000*hi,'upper-proof',stats)
    print('  positive slack in squared um: 25-max7^2 =',25-m,'; witness^2 - 5.010^2 =',v-Q(501,100)**2)
    print('  approximate squared slacks',float(25-m),float(v-Q(501,100)**2))
for key,lo,hi in [('A',Q(9401,2097152),Q(4485636,10**9)),('B',Q(22323,4194304),Q(5326383,10**9))]:
    n,sites=V.read('Spec45.json')['tables'][key]
    S=[(Q(i,n),Q(j,n))for i,j in sites]
    assert len(S)==7
    replay(key,lo,hi)
