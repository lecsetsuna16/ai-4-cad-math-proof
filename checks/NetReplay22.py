"""Offline second implementation for the public R22 archive, commit 0951ffc.
Usage: python NetReplay22.py /path/to/checkout/checks
Read-only. No imports from the project. Python 3.11+, no -O.
Verifies the negative witnesses and previous answers, not the full-domain upper certificates.
"""
import json, gzip, sys
from fractions import Fraction as F
from pathlib import Path
from math import lcm, isqrt
from itertools import product
from functools import cache

if not __debug__: raise RuntimeError('assertions required')
base=Path(sys.argv[1])
def read(name):
    with gzip.open(base/(name+'.json.gz'),'rt',encoding='utf8') as f:
        return json.load(f)
U=read('Public-20')
Z=read('Extra-21')
extra=len(sys.argv)>2
data=json.loads((Path(sys.argv[2]) if extra else base/'Kernel-22.json').read_text(encoding='utf8'))
xyz=range(3)
def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))
def scaled(v):
    d=lcm(*(x.denominator for x in v))
    return [x.numerator*(d//x.denominator) for x in v],d
def axis(defn):
    p,n,wrap,k=defn
    k=list(map(F,k))
    assert len(k)-p-1==n+wrap
    @cache
    def f(t):
        assert 0<=t<=1
        a,b=k[p],k[-p-1]
        x=a+(b-a)*t
        r=[F(l<=x<h if t<1 else l<x<=h) for l,h in zip(k,k[1:])]
        for q in range(1,p+1):
            def nxt(i):
                u=k[i+q]-k[i]
                v=k[i+q+1]-k[i+1]
                return ((x-k[i])*r[i]/u if u else F(0))+((k[i+q+1]-x)*r[i+1]/v if v else F(0))
            r=[nxt(i) for i in range(len(r)-1)]
        if wrap:
            r[0]+=r.pop()
        assert len(r)==n and min(r)>=0 and sum(r)==1
        return r
    return f
def nullspace(mat):
    m=[r.copy() for r in mat]
    piv=[]
    for c in range(19):
        p=len(piv)
        b=next((i for i in range(p,17) if m[i][c]),None)
        if b is None: continue
        m[p],m[b]=m[b],m[p]
        m[p]=[x/m[p][c] for x in m[p]]
        for i in range(17):
            if i!=p and m[i][c]:
                m[i]=[x-m[i][c]*y for x,y in zip(m[i],m[p])]
        piv.append(c)
    assert len(piv)==17
    for j in sorted(set(range(19))-set(piv)):
        a=[F(i==j) for i in range(19)]
        for i,c in enumerate(piv):
            a[c]=-m[i][j]
        assert all(dot(r,a)==0 for r in mat)
        yield a
def floor12(t):
    return F(isqrt(t.numerator*10**24//t.denominator),10**12)
def test(key,item):
    M=int(key)
    h=item['id']
    j=U['jobs'][h]
    assert j['t']*1000==M and j['G'][0]=='B'
    g=U['geo'][j['geom']]
    B=Z[h]['B']
    assert B['prefix']+[[B['i'],B['received']]]==item['H'] and len(item['H'])==5
    A=B['after']['anchor']
    L=B['after']['rays'][0]['end']
    assert A[1]==L[1]
    X=[[F(y*10**6,j['unit']) for y in p] for p in j['X']]
    V=[F(r[1],j['wscale']) for r in j['w']]
    wl=[F(j['G'][2]*1000)*q for q in (F(63,50),F(63,50),F(5000,3969))]
    for p,(i,y,z) in zip(X,j['G'][5],strict=True):
        assert [p[r]/wl[r] for r in xyz]==[i+F(z%2,2),y+F(z%2,2),F(z,2)]
    u,v=map(axis,j['G'][3:5])
    assert v(F(0))==v(F(1))
    grid=[tuple(F(x,65536) for x in p) for p in g['addresses']]
    gu,gv=[sorted(set(t)) for t in zip(*grid)]
    assert len(grid)==289 and len(gu)==len(gv)==17 and set(grid)==set(product(gu,gv))
    wpt=tuple(map(F,item['uv']))
    assert all(F(1,1000)<t<1-F(1,1000) for t in wpt)
    wire,=g['T'][4]
    edges=[[(F(x,z),F(y,z)) for x,y,z in line] for line in wire]
    t=edges[0][0][1]
    boundary=[(0,t),(1,t),(1,0),(1,1),(0,1),(0,0),(0,t)]
    assert -F(1,1000)<t<=0 and edges==[boundary[i:i+2] for i in range(6)]
    mat=[v(t) for t in gv]
    a,b=nullspace(mat)
    modes=[]
    for i in range(19):
        vec=[a[i]*y-b[i]*x for x,y in zip(a,b)]
        sign=dot(vec,v(wpt[1]))
        assert sign and vec[i]==0
        size=max(map(abs,vec))*(1 if sign>0 else -1)
        vec=[x/size for x in vec]
        assert all(dot(row,vec)==0 for row in mat)
        modes.append(scaled(vec))
    @cache
    def weights(p):
        return scaled([x*y for x in u(p[0]) for y in v(p[1])])[0]
    @cache
    def reference(p):
        f=[x*y for x,y in zip(weights(p),V)]
        return [dot(f,r)/sum(f) for r in zip(*X)]
    for name in (['poles14','axes42'] if extra else ['wide','row','thin']):
        s=item[name]
        t=F(s['s'])
        W=[q*(1+((1-t)*a+t*b)/2**44) for q,a,b in zip(V,A[0],L[0])]
        assert max(W)==1 and min(W)>0 and not j['D']
        groups={}
        for i,(e,r) in enumerate(j['W'][2]):
            d=F(2)**(e-j['b'])
            z=(2**j['b']+r)*d
            assert V[i]==z and z-d/(2 if r else 4)<W[i]<z+d/2
            groups.setdefault(z,[]).append(W[i])
        assert any(max(group)-min(group)>z/2**30 for z,group in groups.items())
        shift=list(map(F,s['shift_nm']))
        P=[[p[r]+F(y[r]*M,2**36)+shift[r] for r in xyz] for p,y in zip(X,A[1])]
        H,hw=scaled(W)
        Y,pd=scaled([p[r] for r in xyz for p in P])
        full=[[x*y for x,y in zip(H,Y[133*r:133*(r+1)])] for r in xyz]
        def check_cell(i,cols,ds):
            # Test the complete perturbed pole in the original BCC cell.
            d=[abs(F(cols[k][i],H[i]*ds[k])-X[i][k])/wl[k] for k in xyz]
            assert max(d)<F(1,2) and sum(d)<F(3,4)
        def sample(p,cols,ds):
            f=weights(p)
            w=dot(f,H)
            assert w>0
            return [F(dot(f,col),w*ds[r]) for r,col in enumerate(cols)]
        def err(p,cols,ds):
            return [x-y for x,y in zip(sample(p,cols,ds),reference(p))]
        def replay(cols,ds):
            for idx,answer in item['H']:
                assert [round(y) for y in err(grid[idx],cols,ds)]==answer
        for i in range(133):
            check_cell(i,full,[pd]*3)
        replay(full,[pd]*3)
        anchor=err(wpt,full,[pd]*3)
        assert anchor==list(map(F,s['witness_nm']))
        gamma=F(s['gamma_nm'])
        gap=M-floor12(dot(anchor,anchor))
        if not extra and name!='wide':
            assert dot(anchor,anchor)>(M-F(1,10**6))**2
        assert dot(anchor,anchor)<=(M-gamma)**2
        shape=set()
        small=[[],[],[]]
        for alt in s['alternatives']:
            row,omit,r=alt['row'],alt['omitted'],alt['axis']
            shape.add((row,omit,r))
            step=F(alt['step_nm'])
            vec,den=modes[omit]
            scale=den*step.denominator
            cols=full.copy()
            ds=[pd]*3
            ds[r]*=scale
            cols[r]=[x*scale for x in full[r]]
            for i in (range(133) if row=='all' else range(19*row,19*(row+1))):
                cols[r][i]+=hw*pd*vec[i%19]*step.numerator
                check_cell(i,cols,ds)
            replay(cols,ds)
            witness=err(wpt,cols,ds)
            d2=dot(witness,witness)
            lower=F(alt['lower_nm'])
            assert floor12(d2)==lower and lower>M+gamma
            small[r].append(lower-M)
            if row=='all':
                for p in grid:
                    assert sample(p,cols,ds)==sample(p,full,[pd]*3)
        assert len(shape)==len(s['alternatives'])
        if name!='wide':
            assert shape==set(product(range(7),range(19),[0] if name=='poles14' else xyz))
        else:
            assert len(shape)==1 and next(iter(shape))[0]=='all'
        # gap is an upper bound on the available pass-side margin, not a safe lower bound.
        print(key,name,len(shape),'anchor gap <=',float(gap),'nm, witness min excess XYZ',
              [float(min(row)) if row else None for row in small],flush=True)
for key,item in data.items():
    test(key,item)
print('PASS witnesses, five old answers per alternative, BCC, weight codes, D, grid nulls' +
      ('.' if extra else ' and wide XYZ.'))
