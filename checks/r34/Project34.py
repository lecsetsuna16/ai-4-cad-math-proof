"""Exact univariate projection. No floating point. Rational quadratic roots kept symbolic.
Inequalities for u,v: a*u+b*v <= c0+c1*s+c2*s^2, strict indicated by last flag."""
from fractions import Fraction as F
from functools import lru_cache
from math import gcd,lcm,isqrt
from itertools import product,combinations
import json,gzip
from pathlib import Path
from Choose34 import load,table,domain,support,signal,structure,put
if not __debug__:raise RuntimeError('assertions required')
Z=F(0);O=F(1);H=O/2
@lru_cache(None)
def roots(c,b,a):
    if not a:return (-c/b,) if b else ()
    k=lcm(c.denominator,b.denominator,a.denominator)
    C,B,A=map(int,(c*k,b*k,a*k));d=gcd(A,B,C)*(1 if a>0 else -1)
    A//=d;B//=d;C//=d
    m=B*B-4*A*C
    if m<0:return ()
    if m==isqrt(m)**2:
        return tuple(sorted(set(F(-B+t*isqrt(m),2*A) for t in (-1,1))))
    return ((A,B,C,-1),(A,B,C,1))
@lru_cache(None)
def enclose(x,k):
    if not isinstance(x,tuple):return x,x
    a,b,c,t=x; d=1<<k; j=isqrt((b*b-4*a*c)*d*d)
    q=F(-b*d+t*j,2*a*d);e=F(t,2*a*d)
    return (q,q+e) if t==1 else (q+e,q)
@lru_cache(None)
def cmp(x,y):
    if x==y:return 0
    # Unique primitive irreducible and index imply equal roots already matched.
    k=12
    while True:
        a,b=enclose(x,k);l,r=enclose(y,k)
        if b<l:return -1
        if r<a:return 1
        k*=2
def textval(x):
    return 'r('+','.join(map(str,x))+')' if isinstance(x,tuple) else str(x)
def display(P):
    return [('[' if a else '(')+textval(l)+','+textval(r)+(']' if b else ')') for l,a,r,b in P]
def cap(P,Q):
    out=[]
    for (x,a,y,b),(p,c,q,d) in product(P,Q):
        i=cmp(x,p);j=cmp(y,q)
        l,e=(p,c) if i<0 else (x,a) if i>0 else (x,a and c)
        r,f=(y,b) if j<0 else (q,d) if j>0 else (y,b and d)
        if cmp(l,r)<0 or l==r and e and f:out.append((l,e,r,f))
    return out
unit=[(Z,True,O,True)]
@lru_cache(None)
def allowed(c,b,a,strict):
    # q >= 0 or q > 0. Use only roots meeting [0,1].
    R=[t for t in roots(c,b,a) if cmp(t,Z)>=0 and cmp(t,O)<=0]
    cuts=[Z]+[t for t in R if t!=Z and t!=O]+[O]
    yes=[]
    def add(l,e,r,f):
        if yes and yes[-1][2]==l and (e or yes[-1][3]):
            x,t,_,_=yes.pop();yes.append((x,t,r,f))
        else:yes.append((l,e,r,f))
    def ok(x):
        v=c+b*x+a*x*x
        return v>0 or v==0 and not strict
    for i,t in enumerate(cuts):
        if i:
            p=cuts[i-1];k=12
            while enclose(p,k)[1]>=enclose(t,k)[0]:k*=2
            if ok((enclose(p,k)[1]+enclose(t,k)[0])/2):add(p,False,t,False)
        if (not strict if t in R else ok(t)):add(t,True,t,True)
    return tuple(yes)
def eliminate(rows):
    plus=[];minus=[];out=set()
    for r in rows:
        a,*v=r
        if not a:out.add(tuple(v));continue
        (plus if a>0 else minus).append(tuple(x/abs(a) for x in v[:-1])+(v[-1],))
    for p,n in product(plus,minus):
        out.add(tuple(x+y for x,y in zip(p[:-1],n[:-1]))+(p[-1] or n[-1],))
    return out
def solve(rows):
    P=unit
    for q in sorted(eliminate(eliminate(rows))):
        P=cap(P,allowed(*q))
        if not P:break
    return P
def prior(pr):
    e,w=pr
    return [(a,b,c,Z,Z,False) for a,b,c in [(O,Z,O),(-O,Z,O),(Z,O,O),(Z,-O,O),(O,-e,w),(-O,e,w)]]
def row(read,k,err):
    (a,b,c,u,v,h),l,r=read
    assert not h and r>=l>0
    low=k-H-err;high=k+H+err
    left=low/(r if low>=0 else l)
    right=high/(l if high>=0 else r)
    op=bool(k%2)
    return [(-u,-v,a-left,b,c,op),(u,v,right-a,-b,-c,op)]
def scan(d,reads):
    pr=domain(d);e=F(d['noise_um'])/F(d['step_um'])
    ks=[]
    for rd in reads:
        r,l,h=rd
        assert r[1]>=0 and r[1]+2*r[2]>=0
        u,v=support(pr,r[3:])
        low=signal(r,Z)+u;high=signal(r,O)+v
        ks.append(range(round(min(l*low,h*low)-e),round(max(l*high,h*high)+e)+1))
    cells={};bad=[];leak=[];at=[];safer=[]
    A=H-d['gamma'];B=H+d['gamma']
    for k in product(*ks):
        P=solve(prior(pr)+sum((row(R,n,e) for R,n in zip(reads,k)),[]))
        if not P:continue
        cells[str(k)]=display(P)
        if len(P)>1:bad.append(k)
        if cap(P,[(Z,True,A,True)]) and cap(P,[(B,True,O,True)]):leak.append(k)
        if cap(P,[(A,True,A,True)]) and cap(P,[(B,True,B,True)]):at.append(k)
        if (cap(P,[(Z,True,A,True)]) and cap(P,[(H,False,O,True)])) or (
             cap(P,[(Z,True,H,True)]) and cap(P,[(B,True,O,True)])):safer.append(k)
    return cells,dict(tested=mathprod(len(c) for c in ks),reachable=len(cells),split=len(bad),
        hard_conflicts=len(leak),endpoint_common=len(at),review_conflicts=len(safer),first_split=bad[:1],
        missed=next((k for k in leak if k not in set(at)),None),
        zero=cells.get(str(tuple(0 for _ in reads))))
def mathprod(a):
    z=1
    for v in a:z*=v
    return z
def representatives(d):
    n=2**d['depth'];menu=table(d)
    rows=sorted({r for r,_,_ in menu.values() if not r[5] and any(r[1:])})
    rep=sorted(min((p for p in menu if menu[p][0]==r),key=lambda p:(abs(2*p[1]-n),p))for r in rows)
    return rep
def audit(d,name,full=True):
    m=table(d);reps=representatives(d)
    result=[];catalog={}
    for n in (range(1,len(reps)+1) if full else [len(reps)]):
        for p in combinations(reps,n):
            reads=[m[q]for q in p]
            if not n:continue
            cells,h=scan(d,reads)
            if n>=2:
                h['structure']=structure(domain(d),tuple(r[0] for r in reads))[0]
                if h['structure']=='closed':assert h['split']==0
            h['points']=p;result.append(h);catalog[str(p)]=cells
    raw=json.dumps(catalog,sort_keys=True,separators=(',',':')).encode()
    Path('Intervals34-'+name+'.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    return result
def main():
    from Generate34 import cases
    D=cases()
    res={}
    for name in ['nominal','base','linear','wide','reversed','diagonal','tiny','review']:
        h=audit(D[name],name,name in ['nominal','base'])
        res[name]=h;print(name,h[-1])
    put('Projection34.json',res)
if __name__=='__main__':main()
