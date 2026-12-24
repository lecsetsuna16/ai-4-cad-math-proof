"""Independent piecewise quadratic adversary for EVERY adaptive nine-query b7 trace."""
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
import json
if not __debug__:raise RuntimeError
H=F(128,5)
def make(segments):
    t,v,s=F(0),F(11,2),F(0);out=[]
    for L,a in segments:
        out.append((t,t+L,v,s,a));t+=L
        v,s=v+L*(s+a*L/2),s+L*a
    assert s==0
    out.append((t,F(2),v,s,F(0)))
    return out
def check(P,allowed):
    for i,(t,r,v,s,a)in enumerate(P):
        assert t<r and abs(a)<=H
        if i==0:assert (t,v,s)==(0,F(11,2),0)
        else:
            x,y,w,p,c=P[i-1];z=t-x
            assert t==y and w+z*(p+z*c/2)==v and p+z*c==s
        vals=[t,r]
        if a and t<t-s/a<r:vals.append(t-s/a)
        for x in vals:
            q=v+(x-t)*(s+(x-t)*a/2)
            assert F(2)<=q<=F(11,2)
    assert P[-1][1]==2 and P[-1][3]==0
    for x in allowed:
        u=[v+(x-t)*(s+(x-t)*a/2)for t,r,v,s,a in P if t<=x<=r]
        assert len(set(u))==1
        q=u[0]
        e=(F(23,5)-q)/2
        assert abs(e)<F(1,10)and round(5*(q+e))==23
def run():
    # Positions in units of 1/64. Midpoints may be half a grid hop.
    wide=make([(F(13,64),-H),(F(13,64),H)])
    tight=make([(F(15,64),-H),(F(3,8),H),(F(9,64),-H)])
    check(wide,[F(i,64)for i in range(16,129)])
    check(tight,[F(15,64)]+[F(i,64)for i in range(41,129)])
    n=0;minfree=9
    for bars in combinations(range(15),8):
        q=(-1,)+bars+(15,);g=[15-(j-i-1)for i,j in zip(q,q[1:])]
        assert sum(g)==128
        f=[j for j,t in enumerate(g)if t==15 and min(g[j-1],g[(j+1)%9])>=13]
        assert f;n+=1;minfree=min(minfree,len(f))
    assert n==comb(15,8)
    site=[128*i//10 for i in range(10)]
    h=F(max(y-x for x,y in zip(site,site[1:]+[128])),32)
    assert round(5*(F(27,5)-H*h*h/8))>=24
    D=dict(wide=wide,tight=tight,shapes=n,least_free=minfree,b7_ten=site,loss=H*h*h/8)
    Path('RingGap42.json').write_text(json.dumps(D,default=str,indent=1),encoding='utf8')
    print(n,minfree,site,D['loss'],wide[-1][2],tight[-1][2])
if __name__=='__main__':run()
