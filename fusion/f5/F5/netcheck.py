"""Independent receiver. No producer imports. Check arrays by de Boor and Bézier identities."""
import json,hashlib,sys
from pathlib import Path
from fractions import Fraction as R
from math import comb,prod
from itertools import product
from functools import lru_cache
O=R(1);Z=R(0)
def read(f):return json.loads(Path(f).read_bytes(),parse_float=R)
def dec(v):return tuple(map(R,v))
def enc(o):return (json.dumps(o,default=str,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def rat(p):return tuple(x/p[-1]for x in p[:-1])
def segs(T,p,n):
    assert len(T)==n+p+1 and 0<=p<n and list(T)==sorted(T)and all(T[i]<T[i+p+1]for i in range(n))
    return [(i,T[i],T[i+1]) for i in range(p,n)if T[i]<T[i+1]]
def mix(A,B,t):return tuple((1-t)*x+t*y for x,y in zip(A,B))
def db(V,T,d,i,u):
    v=V[i-d:i+1].copy()
    for k in range(1,d+1):
        for j in range(d,k-1,-1):
            t=i-d+j;a=T[t];b=T[t+d-k+1]
            assert a<b
            v[j]=mix(v[j-1],v[j],(u-a)/(b-a))
    return v[d]
def split(V,t=O/2):
    a=[];b=[]
    while V:
        a.append(V[0]);b.append(V[-1])
        V=[mix(x,y,t)for x,y in zip(V,V[1:])]
    return a,list(reversed(b))
def val(V,t):return split(V,t)[0][-1]
def subarc(V,t,u):return split(split(V,u)[0],t/u)[1] if u else [V[0]]
def mesh(C,r,s):
    assert len(C)==(r+1)*(s+1)
    return [[dec(p)for p in C[i:i+s+1]]for i in range(0,len(C),s+1)]
def samples(d):return [R(i,d) for i in range(d+1)]if d else [O/2]
@lru_cache(None)
def bern(d,t):return [comb(d,i)*t**i*(1-t)**(d-i)for i in range(d+1)]
def blend(v,t):
    B=bern(len(v)-1,t)
    return tuple(sum((c*z for c,z in zip(w,B)if z and c),Z)for w in zip(*v))
def evaluate(M,a,b):return blend([blend(r,b)for r in M],a)
def tensor(M,T,V,r,s,i,j,x,y):
    return db([db(a,V,s,j,y) for a in M],T,r,i,x)
def full(words,base):
    assert len(set(words))==len(words)and sum((O/base**len(w)for w in words),Z)==1
    S=set(words)
    assert all(set(w)<=set(str(i)for i in range(base)) and all(w[:k] not in S for k in range(len(w)))for w in words)
def weight(M,B):
    full([t[0]for t in B['proof']],4);L=[]
    for code,m in B['proof']:
        Q=M
        for bit in code:
            u,v=divmod(int(bit),2)
            tmp=[split(list(a))[u]for a in zip(*Q)]
            Q=[split(list(a))[v]for a in zip(*tmp)]
        a=min(x[3]for row in Q for x in row)
        if m=='nonpositive_vertex':assert min(Q[i][j][-1]for i in [0,-1]for j in [0,-1])<=0
        elif m=='unresolved':assert a<=0
        else:assert R(m)==a>0;L.append(a)
    if len(L)==len(B['proof']):assert dec(B['weight'])==(min(L),max(p[-1]for z in M for p in z))
    else:assert B['weight']==None
def add(*A):
    P={}
    for a in A:
        for t,c in a.items():P[t]=P.get(t,Z)+c
    return {t:c for t,c in P.items()if c}
def neg(A):return {ij:-c for ij,c in A.items()}
def times(A,B):
    P={}
    for (i,j),a in A.items():
        for (m,n),b in B.items():P[i+m,j+n]=P.get((i+m,j+n),Z)+a*b
    return {k:c for k,c in P.items()if c}
def shift(A,X,Y):
    B={}
    for (i,j),c in A.items():
        for a in range(i+1):
            for b in range(j+1):
                t=comb(i,a)*comb(j,b)*X**(i-a)*Y**(j-b)*c
                B[a,b]=B.get((a,b),Z)+t
    return {ij:c for ij,c in B.items()if c}
def localpower(M):
    r=len(M)-1;s=len(M[0])-1;H=[{}for _ in range(4)]
    for i,j in product(range(r+1),range(s+1)):
        for a,b in product(range(i+1),range(j+1)):
            v=(-1)**(i+j-a-b)*comb(r,i)*comb(s,j)*comb(i,a)*comb(j,b)
            for k,c in enumerate(M[a][b]):H[k][i,j]=H[k].get((i,j),Z)+v*c
    return [add(x)for x in H]
def scalar(A,x,y):return sum((c*x**i*y**j for (i,j),c in A.items()),Z)
def parse(P):return {(i,j):R(c)for i,j,c in P}
def bounds(H,bx):
    a,b,c,d=bx
    J=[]
    for k,dist in enumerate([b-a,d-c]):
        der=lambda P:{(i-1+k,j-k):v*(j if k else i)/dist for (i,j),v in P.items() if (j if k else i)}
        W=H[3];z=[]
        for N in H[:3]:
            num=add(times(der(N),W),neg(times(N,der(W))))
            r=max((i for i,j in num),default=0);s=max((j for i,j in num),default=0)
            C=[sum((v*R(comb(i,m)*comb(j,n),comb(r,m)*comb(s,n))for (m,n),v in num.items()if m<=i and n<=j),Z)for i,j in product(range(r+1),range(s+1))]
            z.append((min(C),max(C)))
        J.append(z)
    return J
def check(src,doc):
    assert enc(doc['source'])==enc(src)and doc['input_sha256']==hashlib.sha256(enc(src)).hexdigest()
    out=doc['base'];p,q=src['degree'];T,V=map(dec,src['knots'])
    mult={'mm':O,'um':O/1000}[src['unit']]
    M=[[(R(x)*R(w)*mult,R(y)*R(w)*mult,R(z)*R(w)*mult,R(w))for x,y,z,w in r]for r in src['controls']]
    U=segs(T,p,len(M));W=segs(V,q,len(M[0]))
    assert out['unit']=='mm' and out['direction']==src['direction'] and out['degree']==[p,q]
    assert list(map(dec,src['domain']))==[(T[p],T[len(M)]),(V[q],V[len(M[0])])]
    assert dec(out['U'])==tuple(r[1]for r in U)+(U[-1][2],)and dec(out['V'])==tuple(r[1]for r in W)+(W[-1][2],)
    assert len(out['blocks'])==len(U)*len(W)
    orders=[];powers={};checks=0;steps=[];marg=[];jb={}
    for n,cell in enumerate(out['blocks']):
        i,j=divmod(n,len(W));a,x,X=U[i];b,y,Y=W[j]
        assert [i,j]==cell['index'] and [a,b]==cell['raw']and dec(cell['box'])==(x,X,y,Y)
        for k,(a0,h0) in enumerate(cell['directed_uv']):
            assert (R(a0),R(a0)+R(h0))==((x,X)if not k else (y,Y))[::src['direction'][k]]
        B=mesh(cell['H'],p,q)
        for r,t in product(samples(p),samples(q)):
            assert tensor(M,T,V,p,q,a,b,x+r*(X-x),y+t*(Y-y))==evaluate(B,r,t)
            checks+=1
        weight(B,cell);H=localpower(B)
        if cell['weight']:
            D,d=dec(cell['weight']);J=bounds(H,(x,X,y,Y))
            assert J==[[dec(y)for y in z]for z in cell['derivative']]
            steps.append(sum(max(map(abs,v))for g in J for v in g)/D**2)
            m=min(J[0][0][0],J[1][1][0]);o=max(abs(u+v)for u,v in product(J[0][1],J[1][0]))
            marg.append((m-o/2)/d**2)
        G=[shift({(u,v):e/((X-x)**u*(Y-y)**v)for (u,v),e in f.items()},-x,-y)for f in H]
        powers[i,j]=G
        for k in (0,1):
            if (i,j)[k]==0:continue
            A=powers[i-1,j]if k==0 else powers[i,j-1]
            N=[add(times(r,A[3]),neg(times(t,G[3])))for r,t in zip(G[:3],A[:3])]
            z=[add(r,neg(t))for r,t in zip(G,A)]
            def order(F):
                return min((ij[k]for f in F for ij in shift(f,x if k==0 else Z,y if k==1 else Z)),default=None)
            v=order(N);lead=[{ij:c for ij,c in shift(g,x if k==0 else Z,y if k==1 else Z).items()if ij[k]==v}for g in N]
            jb[i,j,k]=[order(z),v,lead];orders.append(v)
    assert len(jb)==len(out['jumps'])
    for e in out['jumps']:
        i,j=e['index'];k=e['axis'];x=U[i][1];y=W[j][1]
        assert R(e['at'])==(x,y)[k]and dec(e['span'])==(U[i][1:]if k else W[j][1:])
        assert jb.pop((i,j,k))==[e['Horder'],e['order'],list(map(parse,e['lead']))]
    assert not jb
    # Independently sum every shifted term to reconstruct every chamber.
    S={}
    for b in out['terms']:
        i,j=b['index'];assert (i,j)in powers and (i,j)not in S
        a,b0=dec(b['origin']);assert (a,b0)==(U[i][1],W[j][1])
        S[i,j]=[shift(parse(t),-a,-b0)for t in b['coeff']]
    for (i,j),G in powers.items():
        assert G==[add(*(a[r]for (k,l),a in S.items()if k<=i and l<=j))for r in range(4)]
    g=out['status'];valid=len(steps)==len(powers)
    assert g['positive_controls']==all(v[3]>0 for row in M for v in row)
    assert (g['denominator']=='positive')==valid
    assert g['continuous']==(('jump' if 0 in orders else 'proved')if valid else 'unknown')
    if valid and not 0 in orders:
        assert R(g['L'])==max(steps)
        if min(marg)>0:assert R(g['projected_margin'])==min(marg) and g['embedding']=='xy_strong_monotone'
        else:assert g['embedding']=='unknown'
    else:assert g['embedding']=='unknown'and g['L']==None
    return checks,powers
