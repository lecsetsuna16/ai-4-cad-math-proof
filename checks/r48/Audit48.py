"""Independent exact certificate checks. Does not import any generator or old round."""
from fractions import Fraction as F
from pathlib import Path
from math import prod,comb
from itertools import product,combinations
from functools import lru_cache
from collections import defaultdict,Counter
import json,sys

def load(file):
    return json.loads((folder/file).read_bytes())
def vec(row):return tuple(map(F,row))
def arr(rows):return tuple(map(vec,rows))
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def poly(raw):
    w={tuple(i):F(s) for i,s in raw}
    assert len(w)==len(raw)
    return w
def evaluate(w,p):
    return sum(c*prod(x**k for k,x in zip(ex,p)) for ex,c in w.items())
def convolve(A,B):
    ans=defaultdict(F)
    for a,u in A.items():
        for b,v in B.items():
            ans[tuple(x+y for x,y in zip(a,b))]+=u*v
    return {i:c for i,c in ans.items() if c}
def identity(n):return tuple(tuple(int(i==j) for i in range(n)) for j in range(n))
def matrix_rank(rows):
    # forward echelon using an ordered pivot dictionary
    p={}
    for r in rows:
        r=vec(r)
        for j in sorted(p):
            if r[j]:r=tuple(x-r[j]*t for x,t in zip(r,p[j]))
        k=next((j for j,x in enumerate(r) if x),None)
        if k is not None:p[k]=tuple(x/r[k] for x in r)
    return len(p)

def code(t,d):
    assert 0<=t<=1
    return min((1<<d)-1,t*(1<<d)//1)

def codec(c):
    ans=bytes.fromhex(c['wire']);n=ans[0]
    cols,rows=arr(c['cols']),arr(c['rows'])
    assert list(ans[1:])==[int(x)%256 for v in cols for x in v] and all(
        x.denominator==1 and -128<=x<128 for v in cols for x in v)
    assert tuple(tuple(dot(r,v) for v in cols) for r in rows)==identity(n)
    b,l=vec(c['base']),vec(c['scale'])
    for j,r in enumerate(rows):
        ext=[dot(r,p) for p in product((0,1),repeat=n)]
        assert min(ext)==b[j] and max(ext)-min(ext)==l[j]>0
    def forward(x):return tuple((dot(r,x)-k)/h for r,k,h in zip(rows,b,l))
    def reverse(y):return tuple(dot(r,[k+u*h for k,u,h in zip(b,y,l)]) for r in zip(*cols))
    return forward,reverse

def inspection(job,s):
    d=job['dimension']; I=identity(d); O=(0,)*d
    assert d==4 and job['tau_um']==5 and job['knots']==[[0]*3+[1]*3]*2
    C=list(map(poly,job['dz_um']))
    W=arr(job['net'])
    assert len(W)==len(C)==9 and min(w[-1] for w in W)==F(3,4)
    for k,(x,y,z,w) in enumerate(W):
        i,j=divmod(k,3)
        assert (x,y,z)==(2*i,j,F(i*j,50))
        assert w==(1,F(3,4),1)[i]*(1,F(5,4),1)[j]
    assert arr(job['holes'])==((F(1,4),F(1,4),F(1,16)),(F(3,4),F(1,2),F(1,12)))
    # Biquadratic rational basis is nonnegative, both maximizing corners kept.
    assert s['peaks']==[0,8] and all((t-a)**2+(t-b)**2>r*r
                 for a,b,r in arr(job['holes']) for t in [0,1])
    forms=s['forms']; powers=s['powers']
    assert len(forms)==len(powers)==len(s['polys'])==len(s['kernels'])
    raw={O:F(1)}; fmax=[];ub=[]
    for R,e,p,K in zip(forms,powers,s['polys'],s['kernels']):
        assert e>0 and e%2 and len(R)==matrix_rank(R)==2
        h=defaultdict(F);h[O]=F(-1,4)
        for v in R:
            for a,b in product(range(d),repeat=2):
                h[tuple(x+y for x,y in zip(I[a],I[b]))]+=v[a]*v[b]
        assert {u:v for u,v in h.items() if v}==poly(p)
        for _ in range(e):raw=convolve(raw,h)
        assert matrix_rank(K)==d-2 and all(not dot(u,v) for u in R for v in arr(K))
        ub.append(sum(max(abs(dot(r,t)) for t in product((0,1),repeat=d))**2 for r in R)-F(1,4))
    for k,U in zip(s['peaks'],s['units']):
        u=poly(U);assert all(sum(a)<=1 for a in u)
        l=[evaluate(u,t) for t in product((0,1),repeat=d)]
        assert min(l)>0
        fmax.append(max(l))
        c=convolve(raw,u);c[O]+=5
        assert c==C[k]
    low=max(fmax)*max(prod((F(1,4) if j==i else max(F(1,4),h))**e
                              for j,(h,e) in enumerate(zip(ub,powers))) for i in range(len(ub)))
    assert low==F(s['minus'])<2
    for k in range(1,8):assert C[k]=={O:2,I[(k-1)%4]:1}
    def actual(p):
        assert len(p)==4 and all(0<=x<=1 for x in p)
        # Explicit 9 Euclidean controls, recover heights from the registered Z values.
        real=[(x,y,z+evaluate(c,p)/1000,w) for c,(x,y,z,w) in zip(C,W)]
        H=[(a[2]-b[2])*1000 for a,b in zip(real,W)]
        assert min(H)>0 and max(H)==max(H[0],H[8])
        assert tuple(t-2 for t in H[1:5])==p
        return max(H)-5
    def mask(i,v):return any(dot(row,v) for row in forms[i])
    def scores(V):
        m=[[mask(i,v) for i in range(len(forms))] for v in V]
        counts=tuple(map(sum,zip(*m)))
        return counts,sum(max(F(r,e) for r,e in zip(t,powers)) for t in m),max(
                F(n,e) for n,e in zip(counts,powers))
    for slot in ['natural','fixed','adaptive']:
        c=s[slot];codec(c)
        assert scores(arr(c['cols']))==(tuple(c['counts']),F(c['fixed']),F(c['adaptive']))
    # Exact lower bounds independent of the search. Fixed via a weighted chain.
    prev=F(0);f=F(0)
    for e in sorted(set(powers),reverse=True):
        f+=(F(1,e)-prev)*matrix_rank([row for R,k in zip(forms,powers) if k<=e for row in R])
        prev=F(1,e)
    assert f==F(s['fixed']['fixed'])
    if len(forms)==3:
        assert all(matrix_rank(a+b)==4 for a,b in combinations(forms,2))
        assert powers==[1]*3 and F(s['adaptive']['adaptive'])==(2*d+2)//3
    else:
        assert sorted(powers)==[1,3] and F(s['adaptive']['adaptive'])==2
    # Fully enumerate listed intersection bases, and check that all are present.
    U=list(map(arr,s['spaces']))
    for sel in product([0,1],repeat=len(forms)):
        A=[v for j,R in enumerate(forms) if sel[j] for v in R]
        r=d-matrix_rank(A)
        if r: assert any(matrix_rank(u)==r and all(dot(a,v)==0 for v in u for a in A) for u in U)
    pool=set(sum(U,()))
    vals=[scores(v) for v in combinations(pool,d) if matrix_rank(v)==d]
    assert len(vals)==s['metrics']['bases'] and min(v[1] for v in vals)==f
    assert min(v[2] for v in vals)==F(s['adaptive']['adaptive'])
    total=0
    for w in s['witnesses']:
        j=w['factor'];c=s[w['slot']];x=vec(w['pivot']);R=forms[j];A=w['active']
        assert all(0<a<1 for a in x)
        assert [i for i,Fm in enumerate(forms) if sum(dot(r,x)**2 for r in Fm)==F(1,4)]==[j]
        assert A==[k for k,v in enumerate(arr(c['cols'])) if mask(j,v)]
        assert all(sum(dot(r,x)*dot(r,v) for r in R) for k,v in enumerate(arr(c['cols'])) if k in A)
        fwd,rev=codec(c);points=arr(w['anchors'])
        res=vec(w['residuals'])
        assert tuple(map(actual,points))==res and res[0]<0<min(res[1:])
        assert min(map(abs,res))==F(w['gamma'])>0
        y=list(map(fwd,points))
        for j,t in zip(A,y[1:],strict=True):
            assert [k for k in range(d) if t[k]!=y[0][k]]==[j]
            assert code(t[j],w['m'])==code(y[0][j],w['m'])
        assert w['lower']==len(A)*(1+w['m'])
        total+=len(points)
    seen=set()
    for p in s['paths']:
        w=s['witnesses'][p['witness']]
        x=vec(w['anchors'][p['source']])
        c=s[p['slot']];fwd,rev=codec(c);u=fwd(x);assert rev(u)==x
        bit=[0]*d
        for i,t,b in p['trace']:
            bit[i]+=1
            assert bit[i]==t and b==code(u[i],t)%2
        assert p['n']==sum(bit)
        # All feasible completions of the received prefix have these signs.
        intervals=[(F(code(v,k),1<<k),F(1+code(v,k),1<<k)) for v,k in zip(u,bit)]
        outer=[rev(t) for t in product(*intervals)]
        sign=1
        for R,e in zip(forms,powers):
            lo=hi=F(-1,4)
            for r in R:
                z=[dot(r,y) for y in outer]
                a=max(min(z),sum(min(0,i) for i in r));b=min(max(z),sum(max(0,i) for i in r))
                assert a<=dot(r,x)<=b
                lo+=0 if a<=0<=b else min(a*a,b*b)
                hi+=max(a*a,b*b)
            assert hi<0 or lo>0
            if hi<0:sign*=(-1)**e
        assert p['reject']==(actual(x)>0)==(sign>0)
        seen.add((p['witness'],p['source'],p['slot']))
    assert len(seen)==len(s['paths'])==2*total
    return actual

def old():
    result=load('Costs48.json')
    # Independent lower for the driver subfamily z=0. Targets never equal dyadics.
    for entry in result['exact']:
        m=entry['m'];g=F(3,4<<m);N=3<<(2*m+2);L=5*N//3-int(N*g);U=5*N//3+int(N*g)
        assert F(entry['gamma_um'])==g
        if entry['menu']=='xyz':
            @lru_cache(None)
            def can(a,b,c,d,t):
                if a+c>L or b+d<U:return True
                if t==0:return False
                i=(a+b)//2;j=(c+d)//2
                return ((can(a,i,c,d,t-1) and can(i,b,c,d,t-1)) or
                       (can(a,b,c,j,t-1) and can(a,b,j,d,t-1)))
            assert not can(0,N,0,N,2*m-1) and can(0,N,0,N,2*m)
            assert entry['depth']==2*m
        else:
            # The first question misses one of two pairs. Their active pole
            # needs >=m bits after the missed question. Also exclude fixed <2m.
            assert entry['depth']==m+1
            for k in (0,1):
                fields=[]
                for v in [-g,g]:
                    x,y,z=(F(5,6),F(5,6)+v,0) if not k else (F(1,6),0,F(5,6)+v)
                    assert max(x+y,1-x+z)==F(5,3)+v
                    fields.append((x,(x+y)/2,(1-x+z)/2))
                assert [j for j in range(3) if fields[0][j]!=fields[1][j]]==[1+k]
                assert [code(p[1+k],m-1) for p in fields].count(code(fields[0][1+k],m-1))==2
        # All m,m boxes of x+y or 1-x+z and all m pole boxes have distinct labels.
        step=N>>m
        assert all(h>L or h+2*step<U for h in range(0,2*N,step))
        assert U>L>3*N//2
    assert len(result['exact'])==6
    for t in result['continuum']:
        g=F(3,4<<t['m'])
        assert t['packing']==F(1,6)//(2*g)+2
        assert t['free_bits']==(t['packing']-1).bit_length()
        low=F(5);high=F(31,6);cnt=t['packing']
        clique=[low-g+2*g*i for i in range(cnt)]
        cuts=[low+g+2*g*i for i in range(cnt-1)]
        assert all(0<=v-F(13,3)<=1 for v in clique)
        assert all(low<=clique[i]+g<=high and clique[i]+2*g<=clique[j]
                   for i,j in combinations(range(cnt),2))
        assert cuts[-1]>high-g and cuts[0]==low+g
        assert [sum(v>=c for c in cuts) for v in clique]==list(range(cnt))
    # Exact additive-error tie: same first coordinate after opposite offsets.
    for g in [F(1,6),F(3,1024)]:
        ss=[F(1,12)+(F(5,3)+v)/4 for v in (-g,g)]
        assert ss[0]+g/4==ss[1]-g/4==F(1,2)

def affine(geom):
    for pair in load('Affine48.json'):
        a=pair['input'];c=pair['certificate'];p=c['lower']
        assert all(a[k]==geom[k] for k in ['knots','holes','net','tau_um'])
        t=arr(a['affine']);L=arr(c['rows']);N=arr(c['inverse']);b=vec(c['offset'])
        d=len(L);J=c['index']
        assert all(j in [0,2,6,8] for j in J)
        assert tuple(tuple(dot(r,v) for v in zip(*N)) for r in L)==identity(d)
        for y in product([0,1],repeat=d):
            for i,r in enumerate(t):
                v=r[0]+dot(r[1:],y)
                assert v>=0
                if i not in J:assert v<=5
            assert all(0<=a+dot(h,y)<=1 for a,h in zip(b,L))
        for i,j in enumerate(J):
            assert b[i]==F(1,2)-(t[j][0]-5)/4
            assert L[i]==tuple(-v/4 for v in t[j][1:])
        def f(x):return max(r[0]+dot(r[1:],x)-5 for r in t)
        if p['type']=='midpoint':
            x,y,z=map(vec,[p['x'],p['y'],p['z']])
            assert len(J)==2 and min(x+y)>=0 and max(x+y)<=1
            assert z==tuple((u+v)/2 for u,v in zip(x,y))
            assert min(f(x),f(y),-f(z))==F(p['gap'])==F(1,3)
        else:
            r=F(p['radius']);D=arr(p['right_inverse']);x=vec(p['center'])
            assert r==3*F(p['gap'])==F(1,4) and len(J)==4
            for sig in product((-r,r),repeat=4):
                y=tuple(o+dot(row,sig) for o,row in zip(x,D))
                assert all(0<=z<=1 for z in y)
                assert tuple(t[j][0]+dot(t[j][1:],y)-5 for j in J)==sig

def main():
    old()
    c=load('Circuit48.json')
    mat=c['matrices'];R=vec(c['radii'])
    for i,p in enumerate(arr(c['pivots'])):
        assert all(0<a<1 for a in p)
        assert [j for j,m in enumerate(mat) if sum(dot(row,p)**2 for row in m)==R[j]**2]==[i]
    lines=tuple(arr(K)[0] for K in c['exact_search']['kernels'])
    assert matrix_rank(lines)==2 and all(matrix_rank(ab)==2 for ab in combinations(lines,2))
    assert all(matrix_rank(m)==2 and not any(dot(y,l) for y in m) for l,m in zip(lines,mat))
    for j in (1,2,3):
        for J in combinations(range(3),j):
            assert matrix_rank([r for i in J for r in mat[i]])<=len({v for i in J for v in c['union_J'][i]})
    for z in c['near']:
        t=F(z['tilt']);rs=arr(z['rows'])
        assert F(z['horizontal'])==max(sum(map(abs,r[:2])) for r in rs)==t/(1+t)
        assert matrix_rank(rs)==3 and all(dot(v,(1,1,t))==0 for v in rs[:2])
    print('PASS: dependent kernel lines, isolated cylinders, union ranks and 4 tilts.')
    inp=load('Controls48.json');res=load('Solutions48.json')
    assert len(inp)==len(res)==2
    affine(inp[0])
    calc=[inspection(j,r) for j,r in zip(inp,res)]
    for i,r in enumerate(res):
        for slot in ('natural','adaptive'):
            ts=[p['n'] for p in r['paths'] if p['slot']==slot]
            print('cost',i,slot,len(ts),'lo/hi',min(ts),max(ts),'bits',sum(ts),
                  'payload B',sum((v+7)//8 for v in ts),'total B',sum((3*v+7)//8 for v in ts))
        t=[p['n'] for p in r['paths']]
        print('paired differences [gain,tie,loss]',[sum((a>b)-(a<b)==j for a,b in zip(t[::2],t[1::2])) for j in [1,0,-1]])
    assert min(F(w['gamma']) for w in res[0]['witnesses'])>=F(1,50000)
    for slot in ('natural','adaptive'):
        c=res[0][slot]
        for R in res[0]['forms']:
            assert 2*sum(sum(abs(dot(row,v))*s for v,s in zip(arr(c['cols']),vec(c['scale']))) for row in R)<=8
    assert F(8,1<<21)<F(64,245*50000)
    s=load('Stress48.json');n=s['n'];v=arr(s['cols']);assert matrix_rank(v)==len(v)==2*n
    assert tuple(s['counts'])==tuple(sum(any(t) for t in z) for z in
        [[r[:n] for r in v],[r[n:] for r in v],[tuple(x-y for x,y in zip(r[:n],r[n:])) for r in v]])
    assert max(s['counts'])==(4*n+2)//3 and comb(3*n,2*n)==s['metrics']['subsets']
    z=load('Break48.json')
    assert tuple(calc[1](x)+5 for x in arr(z['same_task']))==vec(z['two_max'])
    assert codec(res[0]['adaptive'])[1](vec(z['fake'][0]))==vec(z['fake'][1])
    assert any(v<0 or v>1 for v in vec(z['fake'][1]))
    assert [x+F(1,4096)*y*y-F(1,2) for x,y in arr(z['tiny'])]==[F(-1,8192),F(1,8192)]
    p,q=arr(z['old_permission'])
    assert [max(x+y,1-x+w)-F(5,3) for x,y,w in (p,q)]==[F(-3,1024),F(3,1024)]
    assert all(code(a,1)==code(b,1) for a,b in zip(p,q))
    x,y,w=vec(z['exact_threshold'])
    assert x+y==F(5,3) and 1-x+w<x+y
    print('PASS: 2 affine optimizers, 6 depth bounds, 2 control laws, 10 isolated pivots, 36 sources with multiplicity,')
    print('72 complete transcripts including terminal interval checks, 20-D basis and negative controls.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions enabled')
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('evidence')
    main()
