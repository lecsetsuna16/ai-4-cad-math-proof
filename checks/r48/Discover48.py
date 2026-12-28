"""Cold-start recognition from the expanded control laws of a restricted patch."""
from fractions import Fraction as Q
from itertools import product, combinations
from Basis48 import solve, encode, decode, span, dot, stress
import json

def add(p,q):
    r=dict(p)
    for k,a in q.items():r[k]=r.get(k,0)+a
    return {k:a for k,a in r.items() if a}

def mono(d,c):return {(0,)*d:Q(c)}
def val(p,x):return sum(a*prod(t**k for k,t in zip(i,x) if k) for i,a in p.items())
def prod(z):
    x=1
    for t in z:x*=t
    return x

def mul(p,q):
    u={}
    for i,a in p.items():
        for j,b in q.items():
            k=tuple(x+y for x,y in zip(i,j))
            u[k]=u.get(k,0)+a*b
    return {k:a for k,a in u.items() if a}

def div(p,q):
    z={};k=max(q)
    while p:
        i=max(p);v=tuple(a-b for a,b in zip(i,k))
        if min(v)<0:return None
        h=p[i]/q[k]
        p=add(p,mul({v:-h},q));z[v]=h
    return z
def pack(p):return [[list(i),str(a)] for i,a in sorted(p.items())]
def unpack(p):return {tuple(i):Q(a) for i,a in p}
def affine_box(p):
    if any(sum(i)>1 for i in p):raise ValueError('non-affine remainder')
    return tuple(sum(a for i,a in p.items() if not sum(i) or a*sgn>0) for sgn in (-1,1))
def D(p,d):
    m={}
    for i,c in p.items():
        for j,n in enumerate(i):
            if not n:continue
            y=list(i);y[j]-=1
            m.setdefault(tuple(y),[Q(0)]*d)[j]+=c*n
    return {k:tuple(v) for k,v in m.items()}
def grad(Dp,x):
    return [val(dict(zip(Dp,col)),x) for col in zip(*Dp.values())]

def catalog(d):
    # Two independent sparse signed forms, quadratic radius 1/2.
    unit=[tuple(int(i==j) for i in range(d)) for j in range(d)]
    forms=[a for a in product((-1,0,1),repeat=d) if
           0<sum(map(abs,a))<=2 and next(x for x in a if x)>0]
    seen=set()
    for a,b in combinations(forms,2):
        p=mono(d,Q(-1,4))
        for row in (a,b):
            f={u:Q(i) for u,i in zip(unit,row) if i}
            p=add(p,mul(f,f))
        key=tuple(sorted(p.items()))
        if key not in seen:
            seen.add(key);yield p,(a,b)

def discover(job):
    d=job['dimension']
    assert job['knots']==[[0,0,0,1,1,1]]*2 and len(job['net'])==len(job['dz_um'])==9
    assert all(Q(row[-1])>0 for row in job['net'])
    kept=[]
    for i in (0,2,6,8):
        u,v=divmod(i,3)
        if all((Q(u,2)-a)**2+(Q(v,2)-b)**2>=r*r
               for a,b,r in [map(Q,h) for h in job['holes']]):kept.append(i)
    rhs=[add(unpack(row),mono(d,-job['tau_um'])) for row in job['dz_um']]
    peak=[];other=[]
    for i,q in enumerate(rhs):
        if max(map(sum,q),default=0)>=2:
            assert i in kept;peak.append(i)
        else:
            lo,hi=affine_box(q)
            assert lo>=-job['tau_um'] and hi<=-2
            other.append(i)
    assert len(peak)>=1
    p=[rhs[i] for i in peak]
    fs=[];es=[];forms=[];tried=0
    for f,g in catalog(d):
        tried+=1;n=0
        while True:
            r=[div(w,f) for w in p]
            if any(q is None for q in r):break
            p=r;n+=1
        if n:
            if not n%2: raise ValueError('even factor, outside demo')
            fs.append(f);es.append(n);forms.append(g)
    assert fs and all(affine_box(q)[0]>0 for q in p)
    limits=[max(Q(1,4),sum(max(sum(max(0,i) for i in a),sum(max(0,-i) for i in a))**2
                               for a in g)-Q(1,4)) for g in forms]
    # Negative product needs at least one negative factor, magnitude <= 1/4 there.
    upper=max(affine_box(q)[1] for q in p)
    minus=upper*max(prod((Q(1,4) if j==i else b)**e for j,(b,e) in enumerate(zip(limits,es)))
                    for i in range(len(fs)))
    assert minus<2
    deriv=[D(f,d) for f in fs]
    mats=[tuple(w.values()) for w in deriv]
    assert all(len(span(m))==2 for m in mats)
    solution=solve(d,mats,es)
    return dict(d=d,peaks=peak,tests=tried,polys=list(map(pack,fs)),powers=es,forms=forms,
        units=list(map(pack,p)),factor_bounds=limits,minus=minus,**solution)

def signbit_demand(res,slot,which,m=6):
    # Construct an interior good anchor, with one alternative per active field.
    fs=list(map(unpack,res['polys']));d=res['d'];cc=res[slot]
    p=fs[which];dp=D(p,d)
    active=[j for j,v in enumerate(cc['cols']) if any(dot(row,v) for row in dp.values())]
    N=2**m
    def err(x):
        f=prod(val(g,x)**e for g,e in zip(fs,res['powers']))
        return max(val(unpack(g),x)*f for g in res['units'])
    for y in product(range(1,10),repeat=d):
        x=tuple(Q(k,10) for k in y)
        if val(p,x) or any(j!=which and val(f,x)==0 for j,f in enumerate(fs)):continue
        u=encode(cc,x)
        if any((u[j]*N)%1==0 for j in active):continue
        slopes=[dot(grad(dp,x),cc['cols'][j]) for j in active]
        if not all(slopes):continue
        side=prod(val(g,x) for j,g in enumerate(fs) if j!=which)
        step=Q(1,N)
        for _ in range(35):
            step/=2
            base=list(u);delta=[]
            for j,r in zip(active,slopes):
                h=step*(1 if side*r>0 else -1)/abs(r*cc['scale'][j])
                base[j]-=h;delta.append(h)
            us=[base]
            for j,h in zip(active,delta):
                v=base[:];v[j]+=(len(active)+1)*h;us.append(v)
            if any(int(w[j]*N)!=int(u[j]*N) for w in us for j in active):continue
            xs=[decode(cc,w) for w in us]
            if any(not 0<k<1 for z in xs for k in z):continue
            values=list(map(err,xs))
            if not values[0]<0<min(values[1:]):continue
            return dict(slot=slot,factor=which,m=m,pivot=x,active=active,anchors=xs,
                       residuals=values,gamma=min(map(abs,values)),lower=(m+1)*len(active))
    raise ValueError('no rational witness using this lattice')

def receive(res,key,answer):
    # The ONLY access to the source is through answer(index, level).
    # Use exact mean-value bounds of the two squared linear forms on cube.
    c=res[key];d=res['d'];lo=[Q(0)]*d;width=[Q(1)]*d;trace=[];sgn=1
    unit_cols=[[z*s for z in v] for s,v in zip(c['scale'],c['cols'])]
    for g,e in zip(res['forms'],res['powers']):
        L=[2*sum(max(sum(max(0,a) for a in row),-sum(min(0,a) for a in row))
                     *abs(dot(row,v)) for row in g) for v in unit_cols]
        # For projected center possibly outside real domain, use clipped value
        # of each linear form. Clipping retains all real images and is 1-Lipschitz.
        J=[j for j,h in enumerate(L) if h>0]
        while True:
            xc=decode(c,[l+w/2 for l,w in zip(lo,width)])
            def clip(r):
                return max(sum(min(a,0) for a in r),min(dot(r,xc),sum(max(0,a) for a in r)))
            a=sum(clip(r)**2 for r in g)-Q(1,4)
            rad=dot(L,width)/2
            if abs(a)>rad:break
            j=max(J,key=lambda j:width[j])
            depth=width[j].denominator.bit_length()
            if depth>160:raise ArithmeticError('undecided')
            bit=answer(j,depth)
            width[j]/=2;lo[j]+=bit*width[j]
            trace.append([j,depth,bit])
        if a<0 and e%2:sgn=-sgn
    return dict(reject=sgn>0,n=len(trace),trace=trace)

def test(job):
    a=discover(job)
    a['witnesses']=[signbit_demand(a,k,j) for k in ('natural','adaptive') for j in range(len(a['polys']))]
    paths=[]
    for i,w in enumerate(a['witnesses']):
        for n,x in enumerate(w['anchors']):
            for k in ('natural','adaptive'):
                y=encode(a[k],x)
                def ask(j,b):return min((1<<b)-1,int(y[j]*(1<<b)))%2
                tr=receive(a,k,ask)
                assert tr['reject']==(w['residuals'][n]>0)
                paths.append(dict(witness=i,source=n,slot=k,**tr))
    a['paths']=paths
    return a

if __name__=='__main__':
    from pathlib import Path
    inputs=json.loads(Path(__file__).with_name('Controls48.json').read_text(encoding='utf8'))
    print(json.dumps([test(j) for j in inputs],default=str,separators=(',',':')))
