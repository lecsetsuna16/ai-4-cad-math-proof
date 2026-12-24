"""Exact registered scalar instrument on a rational trimmed torus.
All tests use synthetic geometry. No addresses from other parts of the experiment."""
from fractions import Fraction as F
from math import floor,ceil
from pathlib import Path
import json,csv,gzip
from itertools import product
if not __debug__: raise RuntimeError
a=F(1,16);t0=F(9,8);eps=F(1,10)
holes=[(F(121,128),t0,a),(F(17,8),F(-5,8),a)]
def arc(x):return min(x%4,4-x%4)
def inside(s,t,r=a):
    u=(s+2)%4-2
    return (-1<=t<=F(3,2) and not(-F(3,8)<u<F(7,8)and abs(t-t0)<r)
      and all(arc(s-c)**2+(t-d)**2>=p**2 for c,d,p in holes))
def bump(x,y):return (max(F(0),1-16*x*x)*max(F(0),1-64*y*y))**3
def reading(x,y,w):
    g=bump(x,y);return 2+5*w*g/(1+(w-1)*g)
def cap(y):return 1/bump(0,y)-1
def floorbad(y):return F(7,3)*cap(y)
def code(x):return max(0,min(62,round(x*5)))
def tests(b):
    h=F(4,2**b)
    return [(i*h,j*h) for j in range(floor(F(1,8)/h)+1) for i in range(floor(F(1,4)/h)+1)]
def pos(x,y,b):
    return [int(x*2**b/4),int((t0+y+1)*2**b/4)]
def plan(b,eta,guard,wide=a,shared=False):
    # The center of any nontrivial guaranteed sensor lies in this strip or in the
    # reflected one. The other holes and the outer rim are outside its reach.
    W=cap(wide);H=floorbad(a)
    best=None;count=0
    for x,y in tests(b):
        if y<wide or (eta+guard and y<=wide+eta+guard):continue
        count+=1
        upper=reading(max(x-eta,0),y-eta,W)+eps
        lower=reading(x+eta,y if shared else y+eta,H)-eps
        L,R=code(upper),code(lower)
        score=(R-L,lower-upper,-x,-y)
        if R>L and (not best or score>best[0]):
            p=[pos(x,y,b)]+([pos(x,-y,b)]if shared else [])
            best=score,dict(s=str(x),distance=str(y),upper=str(upper),lower=str(lower),good_max=L,bad_min=R,points=p)
    return (best[1]if best else None),count
def collision(b,eta,guard,wide=a):
    """Whole-menu common answer. Independent location errors at each address.
    Monotonicity in g gives an INTERVAL of legal codes at a mandatory address."""
    r=wide;small=a+F(1,2**20)if wide!=a else a
    good=cap(r);bad=floorbad(small)
    assert 1<=good<bad<=4 and reading(0,r,good)==F(9,2) and reading(0,small,bad)==F(11,2)
    assert ceil(wide*2**b/4)==ceil(small*2**b/4)
    p=[]
    for x,y in tests(b):
        if y<wide or (eta+guard and y<=wide+eta+guard):
            assert y<small or (eta+guard and y<=small+eta+guard)
            p.append([str(x),str(y),63]);continue
        def limits(w):
            return code(reading(x+eta,y+eta,w)-eps),code(reading(max(x-eta,0),y-eta,w)+eps)
        l,u=limits(good);v,t=limits(bad)
        assert max(l,v)<=min(u,t)
        p.append([str(x),str(y),max(l,v)])
    return dict(good=[str(r),str(good)],bad=[str(small),str(bad)],matching=p)
def ordered(b,e):
    # Try a reflection pair. Split EACH possible source's common |vertical shift|
    # independently, then use separation in either order statistic.
    options=[]
    for x,y in tests(b):
        if y<=a+2*e:continue
        good=[];bad=[]
        for l,r in ((0,e/2),(e/2,e)):
            good.append([code(reading(max(x-e,0),d,cap(a))+eps)for d in (y+l,y-r)])
            bad.append([code(reading(x+e,d,floorbad(a))-eps)for d in (y+r,y-l)])
        gap=min(max(z-h for z,h in zip(high,low))for high in bad for low in good)
        if gap>0:options.append((gap,-x,-y,good,bad))
    if not options:return None
    k,x,y,g0,g1=max(options)
    return dict(points=[pos(-x,-y,b),pos(-x,y,b)],upper_good=g0,lower_bad=g1,code_gap=k)
def run():
    Q=json.loads(gzip.decompress(Path('Surfaces41.json.gz').read_bytes()))['trim']['torus']
    assert Q['outer']==['0','4','-1','3/2'] and Q['u_period']=='4'
    assert [[F(q)for q in h]for h in Q['disks']]==[list(r)for r in holes]
    assert Q['slot']==['-3/8','7/8','17/16','19/16']
    rows=[]
    for name,b,e,r in [('exact',6,F(0),a),('band',8,F(0),F(38,512)),('jitter',8,F(1,256),a)]:
        s,c=plan(b,e,e,r);assert s
        co=collision(b-1,e,e,r)
        rows.append(dict(case=name,level=b,eta=str(e),guard=str(e),max_slot=str(r),proof=s,proposals=c,lower=co))
    for name,b,e in [('shared',7,F(1,256)),('large_shared',10,F(1,128))]:
        s,c=plan(b,e,e,shared=True);assert s
        rows.append(dict(case=name,level=b,eta=str(e),guard=str(e),max_slot=str(a),proof=s,proposals=c,
                         lower=collision(b,e,e)))
    for e in (F(1,256),F(1,128)):
        pr=ordered(7,e);assert pr
        rows.append(dict(case='ordered'+str(e),level=7,eta=str(e),guard=str(e),max_slot=str(a),proof=pr,
                    proposals=len(tests(7)),lower=collision(7,e,e),coarser=collision(6,e,e)))
    # A universal bound for arbitrary independent offsets at the larger jitter.
    ratio=F(7,3)*F(27,35)**3
    assert 1<ratio and F(5,4)*(ratio-1)<2*eps
    # Two-dimensional mesh cases: all rows one chart wide at and below 16 columns.
    counts=[]
    for b in (3,4):
        h=F(4,2**b);pts=[(i*h,j*h-1)for i in range(2**b)for j in range(2**b+1)if j*h-1<=F(3,2)]
        assert all(inside(x,y,F(38,512))for x,y in pts)
        counts.append([b,len(pts),str(2*F(64,5)*h*h/8)])
    for w in rows:
        p=w['proof'];q=len(p['points']);b=w['level']
        w.update(asks=q,explicit=4+q*(2*b+1+6),synced=4+q*6)
        print(w['case'],b,p['points'],p.get('good_max',p.get('upper_good')),p.get('bad_min',p.get('lower_bad')),w['explicit'],w['proposals'])
    out=dict(menu=rows,upper_ratio=str(ratio),grids=counts)
    Path('Ring41.json').write_text(json.dumps(out,indent=1),encoding='utf8')
if __name__=='__main__':run()
