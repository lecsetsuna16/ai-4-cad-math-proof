"""Read only the JSON examples. Rational polar extraction, derivatives and annulus checks.
No generator/receiver imports. Run with Python 3.11 or later, without -O.
"""
from fractions import Fraction as Q
from pathlib import Path
from functools import lru_cache
from math import comb
from itertools import product
import json
if not __debug__: raise RuntimeError('Assertions required')
DIR=Path(__file__).resolve().parent.parent/'F5'
Z,O=Q(0),Q(1)
def seq(a):return tuple(map(Q,a))
def samples(n):return [Q(2*j+1,2*(n+1)) for j in range(n+1)]
def blend(row,B):return tuple(sum((v*b for v,b in zip(col,B,strict=True) if b),Z) for col in zip(*row))
@lru_cache(None)
def basis(n,x):return tuple(comb(n,j)*x**j*(1-x)**(n-j) for j in range(n+1))
def ev(net,s,t):
    return blend([blend(r,basis(len(r)-1,t))for r in net],basis(len(net)-1,s))
def mesh(raw,p,q):
    assert len(raw)==(p+1)*(q+1)
    return [[seq(t) for t in raw[i:i+q+1]] for i in range(0,len(raw),q+1)]
def polar(C,T,p,k):
    # Polar points with h copies of T[k+1], p-h copies of T[k].
    for h in range(p+1):
        V=C[k-p:k+1]
        for level,t in enumerate([T[k+1]]*h+[T[k]]*(p-h)):
            W=[]
            for j,(a,b)in enumerate(zip(V,V[1:])):
                i=k-p+level+j+1;hi=T[k+1+j];lo=T[i]
                W.append(blend([a,b],[(hi-t)/(hi-lo),(t-lo)/(hi-lo)]))
            V=W
        yield V[0]
def trace(net,ax,t,last,h):
    # Taylor coefficients of a fixed transverse slice via endpoint differences.
    rows=net if ax==0 else list(zip(*net))
    V=[blend(r,basis(len(r)-1,t))for r in rows];p=len(V)-1
    if last:V.reverse();h=-h
    out=[]
    for k in range(p+1):
        out.append(tuple(comb(p,k)*a/h**k for a in V[0]))
        V=[tuple(b-a for a,b in zip(u,v))for u,v in zip(V,V[1:])]
    return out
def order(a,b):
    H=next((k for k in range(len(a))if a[k]!=b[k]),None)
    for n in range(2*len(a)-1):
        for d in range(3):
            if sum(a[i][d]*b[n-i][-1]-b[i][d]*a[n-i][-1] for i in range(max(0,n-len(a)+1),min(n+1,len(a)))):
                return H,n
    return H,None
def base(s,r):
    p,q=s['degree'];U,V=map(seq,s['knots'])
    k=Q(1,1000)if s['unit']=='um' else O
    H=[[(x*w*k,y*w*k,z*w*k,w) for x,y,z,w in map(seq,row)]for row in s['controls']]
    spans=lambda T,p:[i for i in range(p,len(T)-p-1)if T[i]<T[i+1]]
    A=spans(U,p);B=spans(V,q);cells={}
    for f in r['base']['blocks']:
        i,j=f['index'];u=A[i];v=B[j]
        assert f['raw']==[u,v]and seq(f['box'])==(U[u],U[u+1],V[v],V[v+1])
        m=[list(polar(row,V,q,v))for row in H]
        M=[list(row) for row in zip(*(list(polar(col,U,p,u))for col in zip(*m)))]
        assert M==mesh(f['H'],p,q)
        assert (i,j) not in cells
        cells[i,j]=(M,seq(f['box']))
    assert len(cells)==len(A)*len(B)
    seen=set()
    for j in r['base']['jumps']:
        i,l=j['index'];axis=j['axis'];a,H0=cells[i-1+axis,l-axis];b,H1=cells[i,l]
        assert (i,l,axis) not in seen;seen.add((i,l,axis))
        orders=[order(trace(a,axis,t,True,H0[2*axis+1]-H0[2*axis]),trace(b,axis,t,False,H1[2*axis+1]-H1[2*axis]))
                for t in samples(2*(p if axis else q))]
        early=lambda z:min((x for x in z if x is not None),default=None)
        # first nonzero Taylor coefficient cannot vanish on the entire test lattice
        assert tuple(map(early,zip(*orders)))==(j['Horder'],j['order'])
    assert len(seen)==2*len(A)*len(B)-len(A)-len(B)
    return cells
def src_at(m,box,u,v):
    l,h,j,k=box
    assert l<=u<=h and j<=v<=k
    return ev(m,(u-l)/(h-l),(v-j)/(k-j))
def radial(r,cells):
    b=r['B'];n=sum(r['base']['degree'])
    ((cx,cy),ri),((X,Y),ro)=b['circles']
    cx,cy,X,Y,ri,ro=seq([cx,cy,X,Y,ri,ro])
    assert ro>ri>0 and (ro-ri)**2>(X-cx)**2+(Y-cy)**2
    total=0
    for desc in b['atlas']:
        sync=desc['schedule']=='synchronized'
        N=4*n+3 if sync else 2*n
        assert desc['degree']==[n,N] and len(desc['patches'])==4
        nets=[]
        for i,p in enumerate(desc['patches']):
            net=mesh(p['H'],n,N);nets.append(net)
            assert min(h[-1]for row in net for h in row)>0
            m,box=cells[tuple(p['source'])]
            for s,a in product(samples(n),samples(N)):
                t=(2*a+a*a)/3 if sync else a
                d=1+t*t;z=1 if not sync else (1-a)**2*(1+2*a)+a*a*(3-2*a+Q(4*n,3)*(1-a))/2**n
                x,y=(1-t*t)/d,2*t/d
                for _ in range(i):x,y=-y,x
                R=ri+(ro-ri)*s
                ref=src_at(m,box,cx+(X-cx)*s+R*x,cy+(Y-cy)*s+R*y)
                assert ev(net,s,a)==tuple(u*d**n*z for u in ref)
                total+=1
        if sync:
            for m,t in zip(nets,nets[1:]+nets[:1]):
                for x,y in zip(m,t):
                    assert x[-1]==y[0] and all(2*v==l+h for l,v,h in zip(x[-2],x[-1],y[1]))
    return total
def ruled(r,cells):
    b=r['B'];a=Q(b['offset']);r0,r1=seq(b['radii']);x0,y0=seq(b['center'])
    n,m=b['degree'];assert (n,m)==(3,12) and 0<a<r0<r1
    assert seq(b['radicands'])==(r0**2-a**2,r1**2-a**2)
    # Bound tan^2(angle difference / 2) using the ratio of the two half-angle scales.
    assert (r0+a)*(r1-a)<4*(r0-a)*(r1+a) and 3*r1>5*r0
    total=0
    for chart,(side,up)in zip(b['charts'],[(1,1),(-1,1),(-1,-1),(1,-1)],strict=True):
        net=mesh(chart['coeff'],n,m)
        assert min(z[5] for row in net for z in row)>0
        for s,t in product(samples(n),samples(m)):
            if side*up<0:t=1-t
            def arc(rad):
                h=(rad-side*a)/(rad+side*a)*t*t
                return 1+h,side*rad*(1-h)/(1+h),2*rad*t*up/((rad+side*a)*(1+h))
            d,x,k=arc(r0);e,y,l=arc(r1)
            X=x0+(1-s)*x+s*y;z=max(Z,X-a-x0)**3
            true=(X,y0,(1-s)*k,s*l,z,1)
            assert ev(net,s,t if side*up>0 else 1-t)==tuple((d*e)**n*q for q in true)
            total+=1
    # independent check on the mother branches supplying this special graph
    for (i,j),(M,box) in cells.items():
        for s,t in product(samples(3),samples(2)):
            U=box[0]+s*(box[1]-box[0]);V=box[2]+t*(box[3]-box[2])
            assert ev(M,s,t)==(U,V,max(Z,U-a-x0)**3,O)
    return total
def cusp(s,r,cells):
    # For the two closed polynomial branches use the original XY coordinates.
    k=Q(5,8);a=Q(1,8)
    assert r['B']['tangent']['axis']==0 and seq(r['B']['tangent']['point'])==(k,O/2)
    assert r['base']['degree']==[3,2]and set(cells)=={(0,0),(1,0)}
    for (i,j),(M,box) in cells.items():
        assert box==((0,k,0,1) if i==0 else (k,1,0,1))
        for x,y in product(samples(3),samples(2)):
            u=box[0]+x*(box[1]-box[0])
            assert ev(M,x,y)==(u,y,max(Z,u-k)**3,O)
    radii=set()
    for ring in s['loops']:
        assert len(ring)==4
        for seg in ring:
            R=Q(seg['radius']);radii.add(R);assert seq(seg['center'])==(O/2,O/2)
            C=[(x*w,y*w,w) for x,y,w in map(seq,seg['controls'])]
            assert len(C)==3 and min(t[2] for t in C)>0
            for z in samples(4):
                x,y,w=blend(C,basis(2,z))
                assert (x-w/2)**2+(y-w/2)**2==(R*w)**2
    assert radii=={a,3*a}
    for d in range(4,40):
        y=Q(1,2**d);h=y*y/(2*a)
        assert a*a<(a-h)**2+y*y<9*a*a and h>0
    print("Tangent: two graph identities, arc loci and 36 cusp points PASS")
def main():
    n=blocks=cnt=joins=atlas=0
    for file in sorted((DIR/'inputs').glob('*.json')):
        s=json.loads(file.read_bytes(),parse_float=Q);r=json.loads((DIR/'certs'/file.name).read_bytes(),parse_float=Q)
        M=base(s,r)
        n+=1;blocks+=len(M);joins+=len(r['base']['jumps'])
        cnt+=len(M)*(s['degree'][0]+1)*(s['degree'][1]+1)
        if r['B']['status']=='exact':atlas+=radial(r,M)
        if r['B']['status']=='exact_algebraic':atlas+=ruled(r,M)
        if file.stem=='tangent':cusp(s,r,M)
    assert (n,blocks,cnt,atlas)==(40,140,2074,4716)
    print('PASS inputs, blocks, polar vectors, jump comparisons, atlas identities:',n,blocks,cnt,joins,atlas)
if __name__=='__main__':main()
