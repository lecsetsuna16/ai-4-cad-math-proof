"""Rational reintegration by de Boor evaluation + interpolation. Independent of R50 generation."""
import sys, json, csv
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import comb,lcm,isqrt
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'input'))
import VerifyGeom49 as geom
import AuditTube49 as tube

def rd(k):return json.loads((ROOT/'input'/(k+'49.json')).read_bytes())
def get(d,k):return json.loads((d/(k+'50.json')).read_bytes())
def wire(z):return json.dumps(z,default=str,separators=(',',':'),ensure_ascii=False,sort_keys=True).encode()
def v(a):return tuple(map(F,a))
def norm2(a):return sum(t*t for t in a)
def sub(a,b):return tuple(x-y for x,y in zip(a,b,strict=True))
def eu(v):return tuple(x/v[-1] for x in v[:-1])
def root(z,inc=True,n=14):
    p=10**n;t=isqrt(z.numerator*p*p//z.denominator)
    return F(t+int(inc and t*t*z.denominator<z.numerator*p*p),p)
def ceiling(z,n=9):return F(-(-z*10**n//1),10**n)
def readpanel(g):
    return dict(g,deg=g['degrees'],knots=list(map(v,g['knots'])),points=list(map(v,g['points'])),
                outer=list(map(v,g['outer'])),holes=list(map(v,g['holes'])))
def original(g,x):
    P=geom.pt(geom.controls(g),x)
    return [tuple(y/1000 for y in p[:3])+(p[3],) for p in P]
def knotboxes(g):
    I,J=[sorted(set(k)) for k in g['knots']]
    return [(a,b,c,d) for a,b in zip(I,I[1:]) for c,d in zip(J,J[1:])]
def restriction(g,P,t):
    a,b,c,d=t;p,q=g['deg']
    return geom.recover2([[geom.eval4(g,P,(a+(b-a)*F(i,p),c+(d-c)*F(j,q)))
                           for j in range(q+1)]for i in range(p+1)])
def verify_tri(g,raw,S):
    p,q=g['deg'];n=p+q;derived=[];shared=[];records=[]
    ix=[(i,j) for i in range(n+1) for j in range(n-i+1)]
    for (t,L,U),box in zip(raw,knotboxes(g),strict=True):
        assert v(t)==box and len(L)==len(U)==len(ix)
        a,b,c,d=box
        derived.append([box,restriction(g,g['points'],box)])
        shared.append([t,L,[x for (i,j),x in zip(ix,U) if i+j<n]])
        for P,reverse in [(list(map(v,L)),False),(list(map(v,U)),True)]:
            assert min(row[3] for row in P)>0
            for i,j in ix:
                u=F(i,n);y=F(j,n);w=1-u-y
                weights=[comb(n,h)*comb(n-h,k)*u**h*y**k*w**(n-h-k) for h,k in ix]
                M=tuple(sum(x*t for x,t in zip(z,weights)) for z in zip(*P))
                s,r=(1-u,1-y) if reverse else (u,y)
                assert M==geom.eval4(g,g['points'],(a+(b-a)*s,c+(d-c)*r))
        assert [L[ix.index((i,n-i))] for i in range(n+1)]==[U[ix.index((n-i,i))] for i in range(n+1)]
    meta=[g['deg'],g['knots'],g['outer'],g['holes']]
    # Reconstructed controls are fractions; input seams use the same canonical form.
    for tag,param in enumerate([g['points'],derived,raw,shared]):
        arr=wire([tag,*meta,param])
        assert len(arr)==S[tag]['bytes'],(tag,len(arr),S[tag])
def roundcheck(g,P,row):
    k,l=row['bits']
    YY=[v(x) for x in P]
    X=[eu(x) for x in YY]
    def quant(x,b):
        a,c=divmod(x.numerator*(1<<b),x.denominator)
        return F(a+(2*c>x.denominator or 2*c==x.denominator and a%2),1<<b)
    W=[quant(x[-1],l)/x[-1] for x in YY];assert min(W)>0
    D=[norm2([quant(a,k)-a for a in x]) for x in X]
    def bound(index):
        h=[W[i] for i in index]
        a,b=root(min(h),False),root(max(h))
        dd=max(norm2(sub(X[i],X[j])) for i in index for j in index)
        xx=root(max(D[i] for i in index))
        ww=root(dd)*(b-a)/(b+a)
        return tuple(ceiling(e*1000) for e in [xx,ww,xx+ww])
    G=bound(range(len(X)));assert v(row['global_um'])==G
    arrays=[]
    for a,b,c,d in knotboxes(g):
        axis=[geom.values(K,r,u) for K,r,u in zip(g['knots'],g['deg'],[(a+b)/2,(c+d)/2])]
        ids=[i*(len(g['knots'][1])-1-g['deg'][1])+j for (i,_),(j,_) in product(*axis)]
        arrays.append(bound(ids))
    assert tuple(map(max,zip(*arrays)))==tuple(F(row[k]) for k in ('xyz_um','weight_um','joint_um'))
def captable(g,T,cert):
    # Obtain homogeneous patches by solving interpolation equations, not by inserting knots.
    J=knotboxes(g)
    @lru_cache(None)
    def coeff(p):
        H=original(T,p)
        Z=[]
        for B in J:
            P=restriction(g,H,B);K=lcm(*(x.denominator for row in P for x in row))
            Z.append([tuple(int(K*x) for x in v) for v in P])
        return Z
    computed=[[ [F(0),F(0)] for _ in range(16)] for _ in J]
    def lim(P):
        return [max(F(norm2(v[:j]),v[3]**2) for v in P) for j in (2,3)]
    for i in range(8):
        c=coeff((F(3,8),F(3,8),F(2*i+1,16)))
        row=cert['full'][i];full=[[F(0),F(0)] for _ in J]
        for p in geom.vertices(['01','01',format(i,'03b')]):
            for t,(A,B) in enumerate(zip(coeff(p),c)):
                P=tube.products(A,B,3,3)
                full[t]=list(map(max,zip(full[t],lim(P))))
                if not any(any(z[:3]) for z in P):continue
                # Generator orders y halves first. Audit orders x halves first.
                for a,L in enumerate(geom.children(P,5,5)):
                    for b,U in enumerate(geom.children(L,5,5)):
                        m=[0,2,1,3];k=4*m[a]+m[b]
                        computed[t][k]=list(map(max,zip(computed[t][k],lim(U))))
        assert [[ceiling(root(y)*1000) for y in z] for z in full]==[list(v(z)) for z in row]
    for z,r in zip(computed,cert['tiled'],strict=True):
        assert [[ceiling(root(y)*1000) for y in h] for h in z]==[list(v(h)) for h in r]
def sourcecheck(d):
    G=rd('Atlas');S={}
    for k,row in G.items():
        geom.checkatlas(row['chart'],row['atlas']);S[k]=geom.collocate(row['chart'])
    tube.audit(G,S,rd('Tube'),rd('Dimension'))
    e=rd('Peaks')['central'];geom.judge(G['M']['chart'],S['M'],G['M']['chart']['prefix'],1,e['proof'],F(4716,1000))
    R=rd('Regression')[4];geom.judge(R['chart'],geom.collocate(R['chart']),[],0,R['proof'],F(5))
    Z=get(d,'Panels');Seam=get(d,'Seam')['source']
    panels={k:readpanel(g) for k,g in Z.items()}
    M=rd('Evaluation')['drivers_and_cut'][3]
    for k,r,x in [('M',G['M']['chart'],v(M[1])),('T',G['T']['chart'],v(['3/8','3/8','9/16'])),('R',R['chart'],())]:
        g=panels[k]
        assert original(r,x)==g['points'] and g['deg']==r['deg'] and g['knots']==list(map(v,r['knots']))
        assert g['outer']==list(map(v,r['trim']['ccw']))
        trim=r['trim'];assert g['holes']==list(map(v,trim['cw']+([trim['option']] if trim['option'] else [])))
    panels.update({k:readpanel(Seam[k]) for k in ('A','B')})
    sizes=get(d,'Sizes');raw=get(d,'Expanded');quant=get(d,'Rounding')
    for k,g in panels.items():
        verify_tri(g,raw[k],sizes[k])
        for z in quant[k]:roundcheck(g,g['points'],z)
    for z in quant['T4']:
        for i,r in enumerate(z['per_slot']):
            roundcheck(panels['T'],original(G['T']['chart'],(F(3,8),F(3,8),F(2*i+1,16))),r)
        assert max(F(w['joint_um']) for w in z['per_slot'])==F(z['radius'])
    captable(panels['T'],G['T']['chart'],get(d,'Tiles'))
    print('PASS: R49 exact inputs, both triangle orientations, insertion, rounding, 192 local bounds.',flush=True)
    return panels
if __name__=='__main__':sourcecheck(ROOT/'evidence')
