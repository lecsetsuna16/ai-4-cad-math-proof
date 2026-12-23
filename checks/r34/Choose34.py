"""Select registered measurements from a public rational sheet. Standard library.
A certificate is sufficient on the stated domains. Silence never means infeasibility."""
from fractions import Fraction as F
from itertools import product,combinations
from functools import lru_cache
from pathlib import Path
import json,sys,math
if not __debug__: raise RuntimeError("assertions required")
O=F(1); H=O/2; Z=F(0)
def load(name):
    def cv(x):
        if type(x)==list:return list(map(cv,x))
        if type(x)==dict:return {k:cv(v) for k,v in x.items()}
        if type(x)==str:
            try:return F(x)
            except ValueError: return x
        return x
    return cv(json.loads(Path(name).read_text(encoding="utf8")))
def put(name,v):
    Path(name).write_text(json.dumps(v,indent=1,default=str,ensure_ascii=False)+'\n',encoding='utf8')
def amp(y):return 1-(y-H)**2/(1+y)
def pval(r,s,u,v):
    a,b,c,d,e,h=r
    return a+s*(b+s*c)+d*u+e*v+h*u*v
def signal(r,s):return r[0]+s*(r[1]+s*r[2])
def normal(d):
    rows=sorted((F(x),tuple(map(F,t))) for x,t in d['rows'])
    return rows
def check(d):
    assert 0<d['gamma']<H and d['contract'] in ('hard','review')
    assert d['prior']['sign'] in (-1,1) and 0<=d['prior']['width']<=2
    assert 0<=d['noise_um'] and d['step_um']>0 and d['scale']>0
    assert d['position_um']>=0 and d['clearance_um']>=0 and d['size_um']>0
    w=d['width']; p=d['flat']; C=d['cap']; r=F(d['position_um'],d['size_um'])
    rows=normal(d)
    assert 0<p<w and Z<C<=rows[0][0]-w and rows[-1][0]+w<1
    assert all(a[0]+w<=b[0]-w for a,b in zip(rows,rows[1:]))
    # Geometric model restriction: all enabled locations avoid the crest transition.
    assert F(1,2**d['depth'])-r>=C and r<=p
    cx,cy,rad=d['circle'];assert 0<rad<min(cx,1-cx,cy,1-cy)
    assert all(0<k<=1 for k in d['corner'])
    for x,t in rows:
        assert len(t)==6
        # Absolute coefficient bound for the entire nominal patch.
        assert sum(map(abs,t))*d['scale']<F(9,2)
        assert all((q-x==0 or abs(q-x)-r>=w) for q in (F(i,2**d['depth']) for i in range(1,2**d['depth'])))
    return rows
def table(d):
    rows=dict(check(d)); n=2**d['depth']; r=F(d['position_um'],d['size_um'])
    D=F(d['position_um']+d['clearance_um'],d['size_um'])
    a,b,R=d['circle']; l,j=d['corner']
    out={}
    for i,k in product(range(1,n),repeat=2):
        x,y=F(i,n),F(k,n)
        if min(x,y,1-x,1-y)<=D or x+D>=l and y+D>=j:continue
        if max(Z,abs(a-x)-D)**2+max(Z,abs(b-y)-D)**2<=R*R:continue
        g=d['scale']/d['step_um']
        vals=[amp(y-r)*g,amp(y+r)*g]
        if abs(y-H)<=r: vals.append(g)
        out[(i,k)]=(rows.get(x,(Z,)*6),min(vals),max(vals))
    return out
def domain(d):return (d['prior']['sign'],F(d['prior']['width']))
def legal(pr,u,v):return max(abs(u),abs(v))<=1 and abs(u-pr[0]*v)<=pr[1]
@lru_cache(None)
def verts(pr):
    e,w=pr
    L=[(O,Z,O),(O,Z,-O),(Z,O,O),(Z,O,-O),(O,-e,w),(O,-e,-w)]
    P=set()
    for (a,b,c),(d,f,g) in combinations(L,2):
        det=a*f-b*d
        if not det:continue
        u,v=(c*f-b*g)/det,(a*g-c*d)/det
        if legal(pr,u,v): P.add((u,v))
    assert P
    return sorted(P)
@lru_cache(None)
def support(pr,r):
    # Bilinear objectives have no strict interior extremum.
    a,b,h=r;V=verts(pr);P=set(V)
    for (u,v),(x,y) in combinations(V,2):
        m,n=x-u,y-v
        if h*m*n:
            q=-(a*m+b*n+h*(u*n+v*m))/(2*h*m*n)
            if 0<q<1:P.add((u+q*m,v+q*n))
    return min(a*u+b*v+h*u*v for u,v in P),max(a*u+b*v+h*u*v for u,v in P)
def sign(a,b):return '?' if min(a,b)<0<max(a,b) else '+' if max(a,b)>0 else '-' if min(a,b)<0 else '0'
def signs(r):
    _,a,b,c,d,h=r
    return (sign(a,a+2*b),sign(c-h,c+h),sign(d-h,d+h))
def directions(rows):
    s=list(map(signs,rows))
    ok=all(x[0] in '0+' and '?' not in x for x in s)
    columns=list(zip(*(x[1:] for x in s)))
    return ok and all(c.count('+')<=1 and c.count('-')<=1 for c in columns),columns
def fill(column):
    pos=[i for i,t in enumerate(column) if t=='+'] or [i for i,t in enumerate(column) if t=='0']
    neg=[i for i,t in enumerate(column) if t=='-'] or [i for i,t in enumerate(column) if t=='0']
    return [(a,b) for a,b in product(pos,neg) if a!=b]
@lru_cache(None)
def structure(pr,rows):
    ok,columns=directions(rows)
    if not ok:return 'signs',None
    if all(sum(abs(x) for x in r[1:])==0 for r in rows):return 'constant',None
    for a,b in product(*map(fill,columns)):
        if pr[1]>=2 or a==(b if pr[0]==1 else b[::-1]):
            return 'closed',[a,b]
    return 'no-certificate',None
@lru_cache(None)
def probedata(read,e,pr):
    r,a,b=read;m=(a+b)/2
    lo,hi=support(pr,r[3:])
    assert signs(r)[0] in ('+','0')
    R=max(abs(signal(r,Z)+lo),abs(signal(r,O)+hi))
    return 1/m,(H+e+R*(b-a)/2)/m
@lru_cache(None)
def limits(pr,rows,gamma,contract):
    t=tuple(map(sum,zip(*rows)))
    low,high=support(pr,t[3:])
    A=signal(t,H-gamma)+high;B=signal(t,H+gamma)+low
    C=signal(t,H)+low;D=signal(t,H)+high
    return (B-A if contract=='hard' else min(C-A,B-D)),(A,C,D,B),t
def cert(d,reads,pr):
    rows=tuple(u[0] for u in reads)
    if any(signs(r)[0] not in ('+','0') for r in rows):return None
    g=F(d['gamma']);kind=d['contract'];e=d['noise_um']/d['step_um']
    score,gates,total=limits(pr,rows,g,kind)
    vals=[probedata(R,e,pr) for R in reads]
    err=sum(y for _,y in vals)
    if score<=2*err:return None
    A,C,D,B=gates
    return dict(margin=score-2*err,weights=[x for x,_ in vals],error=err,ideal=total,
                gates=([A+err,B-err] if kind=='hard' else [C-err,D+err]),contract=kind)
def decode(c,K):
    assert c and len(c['weights'])==len(K) and all(type(k)==int for k in K)
    y=sum(x*k for x,k in zip(c['weights'],K))
    a,b=c['gates']
    if c['contract']=='hard':return 'pass' if y<=a else 'reject' if y>=b else 'conflict'
    return 'pass' if y<=a else 'reject' if y>b else 'review'
def select(d):
    menu=table(d);pr=domain(d);groups={}
    for pt,read in menu.items():groups.setdefault(read[0],[]).append(pt)
    cache={};counts=dict(all=0,direct=0,signs=0,closed=0,nontrivial=0,both=0,filled=0)
    best=None; candidates=[];types={}
    for p,q in combinations(menu,2):
        a,b=(menu[pt] for pt in (p,q));pair=(a[0],b[0])
        kind,basis=structure(pr,pair)
        sig=kind!='signs';cl=kind in ('closed','constant')
        key=(a,b)
        if key not in cache:cache[key]=cert(d,key,pr)
        c=cache[key]
        if p==q:raise ValueError
        counts['all']+=1;counts['direct']+=bool(c)
        counts['signs']+=sig;counts['closed']+=cl
        counts['nontrivial']+=bool(cl and all(any(r[1:]) for r in pair))
        counts['both']+=bool(c and cl)
        counts['filled']+=bool(c and cl and any('0' in signs(r)[1:] for r in pair))
        if c and cl:
            types[(p[0],q[0])]=types.get((p[0],q[0]),0)+1
            candidates.append((c['margin'],p,q))
            if best is None or c['margin']>best['margin']:
                best=dict(c,points=[p,q],basis=basis,rows=list(pair))
    if best:
        rr=[menu[p] for p in best['points']]
        best['box_same_direction']=bool(cert(d,rr,(1,F(2))))
        best['separate_error']=sum(probedata(t,d['noise_um']/d['step_um'],pr)[1]+
                (support(pr,t[0][3:])[1]-support(pr,t[0][3:])[0])/2 for t in rr)
    return dict(legal=len(menu),counts=counts,templates={str(k):v for k,v in sorted(types.items())},
                rows=[dict(row=r,signs=signs(r),sites=len(s)) for r,s in groups.items()],
                representative_evaluations=len(cache),selected=best)
if __name__=='__main__':
    if len(sys.argv)>2:
        ans=decode(load(sys.argv[1])['selected'],[int(v) for v in sys.argv[2:]])
        print(ans)
    else:
        obj=select(load(sys.argv[1] if len(sys.argv)>1 else 'Sheet34.json'))
        put('Choice34.json',obj);print(obj['counts'],obj['selected'])
