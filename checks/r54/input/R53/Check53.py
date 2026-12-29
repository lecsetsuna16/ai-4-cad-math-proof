"""Replay of every geometric leaf without calling atlas search, ray search, LP or the R52 inverse chart."""
from collections import Counter
from itertools import combinations_with_replacement,product
import sys,json,time
from pathlib import Path
from fractions import Fraction as Q
from functools import lru_cache
from math import comb
import numpy as np
import Range53 as R
from Domain53 import Atlas,read,S,ROOT,interval,det
from Topology53 import dock,curve,evalnet
from Grid53 import Grid,extract
import Rate53 as C

folder=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evidence'
def data(k):return json.loads((folder/(k+'53.json')).read_bytes())

# Separate blossom coefficient formula. No iterative splitting.
@lru_cache(32768)
def direct(n,x,y):
    assert 0<=x<=y<=S
    def pow1(n,a):return [comb(n,i)*a**i*(S-a)**(n-i) for i in range(n+1)]
    H=[]
    for i in range(n+1):
        u=pow1(n-i,x);v=pow1(i,y);h=[0]*(n+1)
        for j,z in enumerate(u):
            for k,t in enumerate(v):h[j+k]+=z*t
        H.append([z*(1<<29)//(S**n) for z in h])
    return np.array(H,dtype=np.int64),(1<<29)-min(map(sum,H))
def bound(self,x,y=(0,0)):
    # independent broadcast order and floor checks (same mathematical enclosure)
    A,a=direct(self.p,*x);B,b=direct(self.q,*y)
    assert self.m<=2**30 and self.p<=28 and self.q<=20 and max(a,b)<=28
    n=1<<29
    X=(A@self.A.reshape(self.p+1,-1))//n
    H=np.matmul(B,X.reshape(self.A.shape)).reshape(-1,self.A.shape[-1])//n
    E=3-(-self.m*(a+b)//n)
    assert min(H[:,self.dim])>E
    # No float rounding in these sign-aware quotients.
    V=H[:,self.dim,None];W=H+E;T=H-E
    s=min(38,61-(self.m+E).bit_length())
    assert abs(H).max()<=self.m
    L=np.floor_divide(T*(1<<s),V+np.sign(T)*E).min(axis=0)
    M=-np.floor_divide(-W*(1<<s),V-np.sign(W)*E).min(axis=0)
    zz=[(int(u)*2**(38-s),int(v)*2**(38-s)) for u,v in zip(L,M)]
    n=self.dim
    assert all(a<=b for a,b in zz)
    return tuple(zz[:n]),tuple(zz[n+1:2*n+1]),tuple(zz[2*n+1:])
R.Tensor.bound=bound
def directsupport(V,h):
    return sum(min(x*z,y*z) for (x,y),z in zip(V,h,strict=True))
def unpack(c,r,b):
    n=c[2];u,v=c[:2];x,y=r[:2];sg=[]
    I=[[],[]]
    for i,j,w in [(u,x,b.wide),(v,y,b.tall)]:
        # shortest periodic lift. The equality choice matters only for boxes at half a period.
        q=min((j-n*w,j,j+n*w),key=lambda a:(abs(a-i),a))
        p=i//n*n;l=q//n*n
        assert abs(l-p)<=n
        sg.append([1] if q>i else [-1] if q<i else [1,-1])
        if abs(q-i)<=1:
            I[0].append((i-p,i+1-p));I[1].append((q-l,q+1-l))
        else:
            m=max(p,l) if p!=l else (q+i+1)//2
            I[0].append((min(i,m)-p,max(i+1,m)-p));I[1].append((min(q,m)-l,max(q+1,m)-l))
        a,e=I[0][-1];d,f=I[1][-1]
        assert 0<=a<e<=n and 0<=d<f<=n and max(p+a,l+d)<=min(p+e,l+f)
    A=[b.enlarge(k[0]//n,k[1]//n,*h,n) for k,h in zip([c,r],I)]
    return A,sg
def signcheck(A,sg,proof,axis=None):
    signs=list(product(*sg))
    if len(signs)==4:signs=signs[:2]
    assert all(h[-1] for h in A)
    for g,(u,v) in zip(proof,signs,strict=True):
        assert len(g)==3 and all(type(i)==int for i in g)
        g=[k if j!=axis else 0 for j,k in enumerate(g)]
        for _,X,Y,_ in A:
            assert directsupport(X,[u*i for i in g])>0 and directsupport(Y,[v*i for i in g])>0
def subcells(c):
    i,j,n=c
    return [(2*i+k,2*j+l,2*n) for k,l in [(0,0),(0,1),(1,0),(1,1)]]
def replay(A,d):
    roots=list(product(range(A.wide),range(A.tall),[1]))
    r=d['tree'];p=iter(r['sequence']);h=iter(r['directions']);count=Counter()
    stack=list(combinations_with_replacement(roots,2))[::-1]
    while stack:
        c,e=stack.pop();code=next(p)
        assert c[2]==e[2]<=2**r['limit']
        if code=='.':
            u=subcells(c)
            pairs=list(product(u,subcells(e))) if c!=e else list(combinations_with_replacement(u,2))
            stack.extend(pairs[::-1]);count['split']+=1
        elif code=='s':
            assert c!=e
            x=A.box(c)[0];y=A.box(e)[0]
            assert any(max(l,r)>min(u,v) for (l,u),(r,v) in zip(x,y))
            count['sep']+=1
        else:
            assert code in 'gb'
            rect,sign=unpack(c,e,A);signcheck(rect,sign,next(h))
            count['bridge' if code=='b' else 'self' if c==e else 'edge' if c[0]==e[0] or c[1]==e[1] else 'corner']+=1
    assert not r['unknown'] and next(h,None) is None and next(p,None) is None and count==r['counts']
    r=d['ray'];s,t=A.anchor;point=A.point;k=r['axis'];sg=r['sign']
    assert k in [0,1,2] and sg in [1,-1] and tuple(map(Q,r['point']))==point
    x=R.interval(s%1);y=R.interval(t%1)
    _,U,V,ok=A.evaluate(int(s),int(t),x,y);assert ok
    a,b=(k+1)%3,(k+2)%3
    z=det((U[a],U[b]),(V[a],V[b]))
    assert min(sg*A.sense*j for j in z)>0 and r['outward']
    stack=roots[::-1];h=iter(r['directions']);P=iter(r['word'])
    while stack:
        c=stack.pop();i,j,n=c
        code=next(P);W=A.box(c)
        if code=='.':stack.extend(subcells(c)[::-1])
        elif code=='p':
            assert i<=s*n<=i+1 and j<=t*n<=j+1
            signcheck([W],[[1,-1]]*2,next(h),k)
        else:
            assert code=='s' and (any(not W[0][d][0]<=S*point[d]<=W[0][d][1] for d in [a,b])
                or max(sg*l for l in W[0][k])<sg*S*point[k])
    assert next(h,None) is None and next(P,None) is None
    print('pair product + outside ray OK',count,flush=True)
def run():
    start=time.perf_counter()
    import NormalAudit53 as N
    assert C.pack(N.run())==C.pack(data('Normal'))
    d=data('Pick');D=C.load('Inverse')[1]
    assert Q(d['opt'])==Q(D['opt']);I=d['indices'];J=d['decoder']
    assert len(set(I))==96 and len(J)==48 and len({tuple(C.A[i]) for i in I})==96
    # independent linear verification of compressed decoder and removal witnesses
    for i,L in enumerate(J):
        row=[Q(0)]*48
        for k,t in L:
            for j,w in enumerate(C.A[I[k]]):row[j]+=Q(t)*w
        assert sum(map(abs,row))==row[i]==C.N
        assert sum(abs(Q(t)) for k,t in L)<=Q(d['opt'])
    v=list(map(Q,D['dual']))
    assert max(map(abs,v))==Q(d['opt']) and max(abs(sum(x*y for x,y in zip(v,r))) for r in C.A)==C.N
    w=json.loads((ROOT/'input/List53.json').read_bytes())['forced']
    assert len({tuple(C.A[j]) for j,i,p in w})==60
    for j,i,p in w:
        assert all(abs(sum(t*h for t,h in zip(p,row)))*Q(d['opt'])<p[i]*C.N for row in C.A if row!=C.A[j])
    for key in ['Grid','original','half16','pick16','mother16']:
        out=data(key)
        if key=='Grid':
            g=json.loads((ROOT/'input/Fixture53.json').read_bytes());b=extract(g);assert b==out['profile']
            A=Grid(g,b['layout'])
        else:
            if key in ('original','half16'):g,H=read('Wire52-09.bin' if key=='half16' else 'orig')
            else:g=C.load('Skeleton')
            if key=='original':
                assert C.pack(dock(g))==C.pack(out['profile'])
            elif key!='half16':
                wire=(folder/(key+'.bin')).read_bytes()
                assert C.encode(key[:-2],16,d)==wire
                H=C.decode(key[:-2],16,d,wire)
            if key!="original":assert C.pack(dock(g,H))==C.pack(out["profile"])
            A=Atlas(g,H)
            pc=[next(e['pc'] for e in h if e['edge'].endswith('0')) for h in g['faces']['north']['loops']]
            p=[curve(e,Q(1,2)) for e in pc]
            A.point=evalnet(dict(g['faces']['north'],H=H[0]),*[sum(l)/2 for l in zip(*p)])
            A.anchor=(Q(1,2),Q(1,2));A.sense=-1
        replay(A,out)
        A.ring.cache_clear();A.shift.cache_clear();A.enlarge.cache_clear()
    print('standalone verifier PASS',round(time.perf_counter()-start,3))
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    run()
