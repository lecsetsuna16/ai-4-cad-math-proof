"""Deterministic search on a public registered surface. No source or future code read."""
from Core35 import *
from Intervals35 import bridge,total
from collections import defaultdict
from functools import lru_cache
import sys
def gain(y):
    return 1-(y-H)**2/(1+y)
def check(d):
    I=d['interval'];assert I==(-1,1) and d['tau']==5
    P=dom(d);V=vertices(P);assert V
    assert d['width']>0 and d['pair']>0 and 0<d['gap']<1
    q=d['rho_um']/d['length_um'];l=d['flat'];h=d['halfwidth']
    n=2**int(d['mesh']);assert 0<=q<=l<h and d['cap']<=O/n-q
    C=d['features'];assert C==tuple(sorted(C))
    assert C[0][0]/n-h>=d['cap']>0 and C[-1][0]/n+h<1
    assert all(i.denominator==1 for i,r in C)
    assert l<=h<=O/n-q and all((j-i)/n>=2*h for (i,_),(j,_) in zip(C,C[1:]))
    x,y,r=d['circle'];assert min(x,y,1-x,1-y)>r>0
    assert 0<d['scale']<=1 and 0<=d['eta_um'] and 0<=d['guard_um'] and all(0<k<=1 for k in d['cut'])
    # Check 5+s - sign*scale*r >= 0 on I, T. Uses exact extrema.
    gaps=[]
    for _,(c,b,a,*v) in C:
        assert b>=2*abs(a)
        for e in [-1,1]:
            z=e*d['scale'];m=qrng(I,5-z*c,1-z*b,-z*a)[0]
            gaps.append(m-bounds(P,tuple(z*j for j in v))[1])
    assert min(gaps)>=0
    return min(gaps)
def build(d):
    gap=check(d);n=2**int(d['mesh']);A=dict(d['features']);rho=d['rho_um']/d['length_um']
    G=rho+d['guard_um']/d['length_um'];X,Y,r=d['circle'];a,b=d['cut']
    M={}
    for i,j in product(range(1,n),repeat=2):
        x=F(i,n);y=F(j,n)
        if min(x,y,1-x,1-y)<=G or (x+G>=a and y+G>=b):continue
        if max(0,abs(x-X)-G)**2+max(0,abs(y-Y)-G)**2<=r*r:continue
        C=[gain(y+t)*d['scale'] for t in (-rho,rho)]
        if abs(y-H)<=rho:C.append(d['scale'])
        M[i,j]=(A.get(i,(Z,)*6),min(C),max(C))
    return M,gap
def types(M):
    D=defaultdict(list)
    for p in M:
        if any(M[p][0]):D[p[0]].append(p)
    return D
def triplevalue(d,A):
    # signal sum, with one common nuisance vector
    c,b,a,*v=map(sum,zip(*A))
    L,H0=bounds(dom(d),tuple(v))
    g=d['gap']
    return qr(c,b,a,-g)+H0,qr(c,b,a,g)+L,c
@lru_cache(None)
def loss(P,I,e,read):
    (c,b,a,*v),l,h=read
    p,q=bounds(P,tuple(v));x,y=qrng(I,c,b,a)
    return (2*(H+e)+(h-l)*max(abs(x+p),abs(y+q)))/(l+h)
def across(P,I,e,R,G,M,T):
    # For each actual site and code, take its own inverse threshold.
    # Hull the scalar contributions only afterwards, with code parity fixed.
    stage='shape'
    for dep in dependencies(P,R):
        b,a,c,S,op,ray=dep
        if kind(I,b,a)!='peak':continue
        if any(i==j for (i,_),(j,_) in combinations(S,2)):return 'unproved'
        data=[]
        for i,w in S:
            contrib=defaultdict(list)
            for p in G[T[i]]:
                for k,v in menu_codes(P,I,e,M[p]).items():
                    contrib[k].append(term(w,v))
            data.append([(min(v),max(v),bool(k%2)) for k,v in contrib.items()])
        top=-b*b/(4*a);bottom=max(qr(0,b,a,x) for x in I)
        if c+sum(min(x[0] for x in a0)for a0 in data)>top or c+sum(max(x[1]for x in a0)for a0 in data)<bottom:
            if stage=='shape':stage='range'
            continue
        stage='local'
        for L in product(*data):
            lo=c+sum(z[0] for z in L);hi=c+sum(z[1] for z in L)
            if op or any(z[2] for z in L):
                if hi>bottom and lo<=top:return 'unproved'
            elif hi>=bottom and lo<top:return 'unproved'
    return stage

def measure(d):
    M,gap=build(d);G=types(M);P=dom(d);I=d['interval'];e=d['eta_um']
    price={p:loss(P,I,e,M[p]) for p in M}
    table=[];best=None;best_interval=None;stats=Counter()
    assert all(d['plane'])
    # A three-entry true facet is verified separately on all supplied models.
    # When every column has one loss in each direction, this forbids M.
    maxface=max(dot(d['plane'],t)for t in vertices(P[:-2]))
    assert maxface>d['width']
    for T in combinations(sorted(G),3):
        A=tuple(M[G[t][0]][0] for t in T); V=[row[3:] for row in A]
        n=math.prod(len(G[i])for i in T)
        stats['triples']+=n
        signed=all(sum(j>0 for j in col)<=1 and sum(j<0 for j in col)<=1 for col in zip(*V))
        if signed:
            assert all(sum(j>0 for j in col)==sum(j<0 for j in col)==1 for col in zip(*V))
            stats['signs']+=n
        if not det(*V):stats['singular']+=n
        # Minimum loss point on each strip maximizes this additive certificate.
        Q=tuple(min(G[t],key=lambda p:(price[p],p)) for t in T)
        R=tuple(M[p]for p in Q)
        B=screen(P,I,e,R)
        stage=B['stage'];bd=None
        if stage=='unresolved':
            bd=bridge((P,I,e,R))
            stage='gap' if bd['gap'] else 'verified-by-cuts'
        env=across(P,I,e,R,G,M,T)
        if env!='unproved':stats['family_interval']+=n
        U,L,c=triplevalue(d,A)
        delta=min(c-U,L-c)
        good=0
        if delta>0:
            for X in product(*(G[i] for i in T)):
                good+=sum(price[p] for p in X)<delta
        stats['sum_cert']+=good
        if env!='unproved':stats['family_and_sum']+=good
        err=sum(price[p]for p in Q)
        rec=dict(index=T,physical=n,rank3=bool(det(*V)),signs=signed,
                 peaks=len(B['peaks']),shape=B['shape'],stage=stage,whole_strip=env,isolator=bd,
                 qualified=good,points=Q,loss=err,margin=delta-err,low=U+err,high=L-err,
                 threshold=c,factors=[2/(M[p][1]+M[p][2]) for p in Q])
        table.append(rec)
        if good and det(*V):
            if best is None or rec['margin']>best['margin']:best=rec
            if stage!='gap' and (best_interval is None or rec['margin']>best_interval['margin']):
                best_interval=rec
    ans=best_interval or best
    stats['total_sites']=len(M);stats['all_distinct']=math.comb(len(M),3)
    stats['active_sites']=sum(len(v)for v in G.values())
    stats['structural_old']=0
    return dict(counts=dict(stats),peak_slack=gap,templates=table,choice=ans,
                certified_interval=bool(best_interval))
def receive(t,k):
    if t is None:return 'unproved'
    y=dot(t['factors'],k)
    return 'pass' if y<=t['low'] else 'reject' if y>=t['high'] else 'conflict'
if __name__=='__main__':
    if len(sys.argv)==5:print(receive(load(sys.argv[1])['choice'],tuple(map(int,sys.argv[2:]))))
    else:
        d=load(sys.argv[1] if len(sys.argv)>1 else 'Sheet35.json');out=measure(d)
        print(out['counts']);print(out['choice'])
        put('Choice35.json',out)
