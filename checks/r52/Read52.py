"""Decoder for R52. This path receives no original endcap control points."""
from fractions import Fraction as Q
from pathlib import Path
import sys,json
from math import comb
root=Path(__file__).resolve().parent/'evidence'
def mix(P,t):
    return tuple(sum(comb(len(z)-1,i)*t**i*(1-t)**(len(z)-i-1)*Q(v) for i,v in enumerate(z)) for z in zip(*P))
def cart(P):
    if P[3]<=0:raise ValueError('no positive weight')
    return tuple(x/P[-1] for x in P[:3])
def surf(H,u,v,m=6):
    return cart(mix([mix(H[k:k+m],v) for k in range(0,len(H),m)],u))
def receive(folder,slot):
    raw=lambda s:json.loads((folder/(s+'52.json')).read_bytes())
    H=raw('Header');meta=H['packets'][slot];p=meta['places'];T=meta['T'];width=meta['word']
    skel=raw('Skeleton')
    assert not any('H' in skel['faces'][k] for k in ('north','south'))
    mode=meta['mode']
    M=None if mode=='source' else raw('Decoder')['full' if mode=='both' else 'single']
    buf=(folder/slot).read_bytes()
    u=int.from_bytes(buf,'big');left=len(buf)*8;A=[]
    for k in ('north','south'):
        rows=[]
        for i in range(meta['rows']):
            h=[]
            for j in range(4):
                left-=width;a=(u>>left)%2**width
                if a>=1<<(width-1):a-=1<<width
                h.append(Q(a,2**p))
            rows.append(h)
        if M is not None:rows=[[sum(Q(t)*rows[i][j] for i,t in row) for j in range(4)] for row in M]
        Z=[]
        for v in rows:
            x,y,z,w=[Q(round(t*2**40),2**40) for t in v]
            if w<=0:raise ValueError('nonpositive weight')
            Z.append((x-T*w,y,z,w))
        A.append(Z)
    assert left==0
    return skel,A
def wall(skel,A,side,u,v):
    # Native parameters are unchanged. Compose the stored pcurves, no closest-point query.
    assert 0<=u<=1 and 0<=v<=1
    j=min(int(4*u),3);s=4*u-j
    w=skel['faces'][side];Z=w['H']*2
    old=surf(Z[j*27:j*27+30],s,v,3)
    corr=[Q(0)]*3
    for k,name in enumerate(['north','south']):
        e=side+name+str(j)
        pc=next(r['pc'] for L in skel['faces'][name]['loops'] for r in L if r['edge']==e)
        x,y,d=mix(pc['H'],s)
        a=surf(A[k],x/d,y/d)
        b=cart(mix(skel['edges'][e]['space']['H'],s))
        corr=[c+(z0-z1)*(v if k==0 else 1-v) for c,z0,z1 in zip(corr,a,b)]
    return tuple(a+b for a,b in zip(old,corr))
def check(folder=root):
    H=json.loads((folder/'Header52.json').read_bytes())
    for slot in H['packets']:
        g,A=receive(folder,slot)
        for side in ('outer','inner'):
            for v in [Q(0),Q(1,3),Q(1)]:
                assert wall(g,A,side,Q(0),v)==wall(g,A,side,Q(1),v)
            for u in [Q(0),Q(3,16),Q(2,7)]:
                for k,name in enumerate(['north','south']):
                    e=side+name+str(int(4*u))
                    pc=next(r['pc'] for L in g['faces'][name]['loops'] for r in L if r['edge']==e)
                    x,y,d=mix(pc['H'],4*u%1)
                    assert wall(g,A,side,u,Q(1-k))==surf(A[k],x/d,y/d)
    print('header + stripped skeleton + eight cap payloads: synchronized trace checks PASS')
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    check(Path(sys.argv[1]) if len(sys.argv)>1 else root)
