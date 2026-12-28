"""Exact positive-weight panel extraction and on-demand homogeneous triangles.
All H here in mm (unlike upstream archives in microns). No CAD or ML runtime."""
from fractions import Fraction as F
from itertools import product
from math import comb, factorial, prod, isqrt
from pathlib import Path
from functools import lru_cache
import json
HOME=Path(__file__).resolve().parent
def read(name):return json.loads((HOME/'input'/(name+'49.json')).read_bytes())
def wire(a):return json.dumps(a,default=str,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def save(dest,name,a):(dest/name).write_bytes(wire(a)+b'\n')
def v(a):return tuple(map(F,a))
def add(a,b):return tuple(x+y for x,y in zip(a,b,strict=True))
def sub(a,b):return tuple(x-y for x,y in zip(a,b,strict=True))
def scale(t,a):return tuple(t*x for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def n2(a):return dot(a,a)
def norm(a):return max(map(abs,a))
def dehom(a):
    assert a[-1]>0
    return tuple(x/a[-1] for x in a[:-1])
def combine(W,A):
    return tuple(sum(k*x for k,x in zip(W,col,strict=True)) for col in zip(*A))
def sqrtq(z,upper=True,digits=14):
    assert z>=0
    r=10**digits;k=isqrt(z.numerator*r*r//z.denominator)
    return F(k+int(upper and k*k*z.denominator<z.numerator*r*r),r)
def ceilq(z,b=9):
    h=10**b
    return F(-(-z*h//1),h)
def panel(g,theta):
    coeff=[prod(t for i,t in enumerate(theta) if 1<<i & int(mask)) for mask in g['terms']]
    P=[]
    for a in zip(*g['terms'].values(),strict=True):
        x,y,z,w=combine(coeff,[v(x) for x in a]);assert w>0
        P.append((x/1000,y/1000,z/1000,w))
    t=g['trim'];holes=list(map(v,t['cw']))
    if t['option']:holes.append(v(t['option']))
    return dict(degrees=g['deg'],knots=list(map(v,g['knots'])),points=P,outer=list(map(v,t['ccw'])),holes=holes)
def cases():
    R=read('Regression')[4]['chart'];A=read('Atlas');W=read('Evaluation')['drivers_and_cut']
    return dict(T=panel(A['T']['chart'],v(['3/8','3/8','9/16'])),
                M=panel(A['M']['chart'],v(W[3][1])),R=panel(R,()))
def insert(line,U,p,t):
    k=max(j for j,x in enumerate(U) if x<=t);s=U.count(t)
    assert 0<t<1 and s<p and len(U)==len(line)+p+1
    A=list(line[:k-p+1])
    for i in range(k-p+1,k-s+1):
        a=(t-U[i])/(U[i+p]-U[i])
        assert 0<a<1
        A.append(add(scale(1-a,line[i-1]),scale(a,line[i])))
    return A+list(line[k-s:]),U[:k+1]+(t,)+U[k+1:]
def refine(lines,U,p):
    for t in sorted(set(U)-{0,1}):
        while U.count(t)<p:
            made=[insert(line,U,p,t) for line in lines]
            lines=[a for a,_ in made];U=made[0][1]
    return lines
def blocks(g):
    p,q=g['degrees'];U,V=g['knots']
    for K,d in ((U,p),(V,q)):
        assert list(K)==sorted(K) and K[0]==0 and K[-1]==1 and K.count(0)==K.count(1)==d+1
        assert all(K.count(t)<=d for t in set(K)-{0,1})
    w=len(V)-q-1;P=g['points']
    assert len(P)==w*(len(U)-p-1)
    A=refine([P[i:i+w] for i in range(0,len(P),w)],V,q)
    B=list(zip(*refine(list(zip(*A)),U,p)))
    X=sorted(set(U));Y=sorted(set(V))
    for i,j in product(range(len(X)-1),range(len(Y)-1)):
        H=[B[i*p+a][j*q+b] for a,b in product(range(p+1),range(q+1))]
        yield (X[i],X[i+1],Y[j],Y[j+1]),H

def indices(d):
    return [(i,j) for i in range(d+1) for j in range(d+1-i)]
def choose(n,k):return comb(n,k) if 0<=k<=n else 0
@lru_cache(None)
def convert(p,q):
    d=p+q
    def row(i,j):
        return [F(comb(p,a)*comb(q,b)*choose(p-a,j-b)*choose(q-b,i-a),
                  comb(d,i)*comb(d-i,j)) for a,b in product(range(p+1),range(q+1))]
    return {ij:row(*ij) for ij in indices(d)}
def tri(g,p,q,rev=False):
    P=g[::-1] if rev else g;U=convert(p,q)
    assert all(min(row)>=0 and sum(row)==1 for row in U.values())
    return {ij:combine(row,P) for ij,row in U.items()}
def back(T,p,q,rev=False):
    M=convert(p,q);P=[]
    for i,j in product(range(p+1),range(q+1)):
        r=M[i,j];k=len(P);assert r[k]>0 and not any(r[k+1:])
        y=sub(T[i,j],combine(r[:k],P)) if k else T[i,j]
        P.append(scale(1/r[k],y))
    if tri(P,p,q)!=T or any(a[-1]<=0 for a in P):raise ValueError('not a compatible positive homogeneous rectangle')
    return P[::-1] if rev else P
def rational_size(z):
    z=F(z)
    def vi(n):return max(1,(n.bit_length()+6)//7)
    return vi(2*z.numerator if z>=0 else -2*z.numerator-1)+vi(z.denominator)
def qround(z,k):
    return F(round(z*2**k),2**k)
def quantize(g,k,l):
    H=[]
    for a in g['points']:
        w=qround(a[3],l);assert w>0
        H.append(tuple(w*qround(x,k) for x in dehom(a))+(w,))
    return dict(g,points=H)
def qbound(g,k,l):
    Q=quantize(g,k,l)
    def bound(A,B):
        Z=list(map(dehom,A))
        dia=sqrtq(max(n2(sub(a,b)) for a in Z for b in Z))
        X=sqrtq(max(n2(sub(a,dehom(b))) for a,b in zip(Z,B)))
        r=[b[-1]/a[-1] for a,b in zip(A,B)]
        a,b=sqrtq(min(r),False),sqrtq(max(r))
        assert a>0
        W=dia*(b-a)/(a+b)
        return [ceilq(y*1000) for y in (X,W,X+W)]
    K,L=g['knots'];p,q=g['degrees'];N=len(L)-q-1
    def span(K,p):return [i for i in range(p,len(K)-p-1) if K[i+1]>K[i]]
    A=[]
    for i,j in product(span(K,p),span(L,q)):
        ids=[a*N+b for a,b in product(range(i-p,i+1),range(j-q,j+1))]
        A.append(bound([g['points'][h] for h in ids],[Q['points'][h] for h in ids]))
    return dict(bits=[k,l],global_um=bound(g['points'],Q['points']),
                xyz_um=max(a[0] for a in A),weight_um=max(a[1] for a in A),joint_um=max(a[2] for a in A))
def core(g):
    p,q=g['degrees'];d=p+q;rec=[];raw=[];twins=[]
    for B,P in blocks(g):
        L=tri(P,p,q);U=tri(P,p,q,True)
        assert back(L,p,q)==back(U,p,q,True)==P
        assert all(L[i,d-i]==U[d-i,i] for i in range(d+1))
        rec.append([B,P]);raw.append([B,list(L.values()),list(U.values())])
        twins.append([B,list(L.values()),[z for (i,j),z in U.items() if i+j<d]])
    # Same exact trim and chart convention in all layouts. Number of arrays determines modes.
    meta=[g['degrees'],g['knots'],g['outer'],g['holes']]
    payloads=[[tag,*meta,P] for tag,P in enumerate((g['points'],rec,raw,twins))]
    return [dict(rows=[len(g['points']),len(rec)*(p+1)*(q+1),2*len(rec)*len(indices(d)),
                len(rec)*(2*len(indices(d))-d-1)][i],bytes=len(wire(obj))) for i,obj in enumerate(payloads)],raw
def tests():
    records=[]
    for p,q in [(1,1),(2,2),(2,3),(3,2),(3,3),(4,2)]:
        C=convert(p,q);a=(p+1)*(q+1);Z=[]
        for i in range(a):
            z=tuple(F(1+(j==i)) for j in range(a))
            P=[(f,f*f,1-f,F(1)+f) for f in z]
            for b in (False,True):
                assert back(tri(P,p,q,b),p,q,b)==P
        # Corrupt an upper interior value while preserving the whole diagonal
        U=tri(P,p,q,True);U[0,0]=add(U[0,0],(1,0,0,0))
        try:
            assert back(U,p,q,True)!=P
        except ValueError:pass
        records.append([p,q,a,len(C)])
    return records
