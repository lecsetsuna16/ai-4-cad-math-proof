"""A local, synthetic 16-face rational net, supplied without any inverse chart."""
from fractions import Fraction as Q
from pathlib import Path
import json
def cp(i,j):
    i=i%16;j=j%8
    dx,dy=[(1,0),(0,1),(-1,0),(0,-1)][i//4]
    # Explicit nearby grid samples, with independent small rational deformations.
    p,q=[(1000,0),(992,410),(709,711),(406,987)][i%4]
    u,v=dx*p-dy*q,dy*p+dx*q
    r,z=[(1100,426),(1488,520),(1860,399),(1990,0),(1810,-450),(1400,-520),(1060,-407),(970,0)][j]
    w=Q(480+(19*i+7*j+3*i*j)%43,500)
    return tuple(w*t for t in (Q(u*r,10**6)+Q((i*j*7)%11,1700),Q(v*r,10**6)+Q((19*i+j)%13,1200),
             Q(z+(i*37+j*3)%37,1000)+Q(v,5200),1))
def make():
    F={};E={};V={}
    def name(i,j):return 'v'+str((i%4)+4*(j%4))
    def key(i,j,k):return 'e'+str((31*(2*((i%4)+4*(j%4))+k)+7)%32)
    def line(a,b):return dict(breaks=[0,1],deg=1,H=[[*a,1],[*b,1]])
    def use(i,j,k,s,P):return dict(edge=key(i,j,k),sign=s,pc=P)
    for i in range(4):
        for j in range(4):
            c=lambda a,b:cp(i*4+a,j*2+b)
            V[name(i,j)]=[z/c(0,0)[3] for z in c(0,0)[:3]]
            for k in (0,1):
                net=[c(a,0) for a in range(5)] if k==0 else [c(0,a) for a in range(3)]
                E[key(i,j,k)]=dict(ends=[name(i,j),name(i+1-k,j+k)],space=dict(deg=2,breaks=[0,Q(2,5),1] if k==0 else [0,1],H=net))
            L=[use(i,j,0,-1,line((0,0),(1,0))),use(i,j,1,1,line((0,0),(0,1))),
               use(i,j+1,0,1,line((0,1),(1,1))),use(i+1,j,1,-1,line((1,0),(1,1)))]
            F['f'+str((5*(4*i+j)+3)%16)]=dict(deg=[2,2],breaks=[[0,Q(2,5),1],[0,1]],
              periodic_u=False,H=[c(a,b) for a in range(5) for b in range(3)],sense=-1,loops=[L])
    return dict(unit='mm',vertices=V,edges=E,faces=F)
if __name__=='__main__':
    x=Path(__file__).resolve().parent/'input'/'Fixture53.json'
    assert not x.exists()
    x.write_text(json.dumps(make(),default=str,separators=(',',':'),sort_keys=True),encoding='ascii')
