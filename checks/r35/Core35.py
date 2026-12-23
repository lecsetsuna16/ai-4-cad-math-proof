"""Three nuisance variables. Positive circuits by integer maximal minors.
Geometry and evaluation terms are public. Nothing below reads a label."""
import json,math
from fractions import Fraction as F
from itertools import product, combinations
from functools import lru_cache
from pathlib import Path
from collections import Counter
if not __debug__: raise RuntimeError("Assertions required")
O=F(1);Z=F(0);H=O/2
def load(path):
    def cv(v):
        if isinstance(v,list):return tuple(map(cv,v))
        if isinstance(v,dict):return {k:cv(x) for k,x in v.items()}
        if type(v)==str:
            try:return F(v)
            except ValueError:return v
        if type(v)==int:return F(v)
        return v
    return cv(json.loads(Path(path).read_text(encoding='utf8')))
def put(path,v):
    Path(path).write_text(json.dumps(v,default=str,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
def dot(a,x):return sum(i*j for i,j in zip(a,x,strict=True))
def neg(x):return tuple(-j for j in x)
def prior(n,w,band):
    p=[((1,0,0),1),((0,1,0),1),((0,0,1),1),
       ((1,-1,0),band),((0,1,-1),band),((-1,0,1),band)]
    if n:p.append((n,w))
    return tuple((tuple(F(j)*e for j in a),F(b),False) for a,b in p for e in (1,-1))
def dom(d):return prior(d['plane'],d['width'],d['pair'])
def det(x,y,z):
    return x[0]*(y[1]*z[2]-y[2]*z[1])+x[1]*(y[2]*z[0]-y[0]*z[2])+x[2]*(y[0]*z[1]-y[1]*z[0])
@lru_cache(None)
def vertices(P):
    assert all(not q[2] for q in P)
    V=set()
    for rows in combinations(P,3):
        A,B,_=zip(*rows);D=det(*A)
        if D:
            c=list(zip(*A))
            x=tuple(F(det(*(c[:i]+[B]+c[i+1:])),D) for i in range(3))
            if all(dot(x,a)<=b for a,b,_ in P):V.add(x)
    assert V
    return tuple(sorted(V))
@lru_cache(None)
def bounds(P,a):
    v=[dot(a,x) for x in vertices(P)]
    return min(v),max(v)
def qr(c,b,a,x):return c+x*(b+a*x)
def qrng(I,c,b,a):
    v=[qr(c,b,a,x) for x in I]
    if a and I[0]<-b/(2*a)<I[1]:v.append(c-b*b/(4*a))
    return min(v),max(v)
def minors(A):
    if not A:return 1
    if len(A)==1:return A[0][0]
    if len(A)==2:return A[0][0]*A[1][1]-A[0][1]*A[1][0]
    return det(*A)
@lru_cache(None)
def weights(A):
    n=len(A)
    for C in combinations(range(3),n-1):
        T=[tuple(row[x] for x in C) for row in A]
        # Skip if first minor is zero: a primitive positive dependence
        # must have every coefficient nonzero on this support.
        first=minors(T[1:])
        if not first:continue
        q=[first]+[(-1)**i*minors(T[:i]+T[i+1:]) for i in range(1,n)]
        if any(v*first<=0 for v in q):return None
        if any(dot(q,col) for col in zip(*A)):return None
        return tuple(q)
    return None
@lru_cache(None)
def rays(A):
    den=[math.lcm(*(F(x).denominator for x in a)) for a in A]
    B=[tuple(int(x*d) for x in a) for a,d in zip(A,den)]
    out=[]
    for n in range(1,5):
        for S in combinations(range(len(A)),n):
            r=weights(tuple(B[i] for i in S))
            if r:
                w=[den[j]*v for j,v in zip(S,r)]
                out.append(tuple((j,F(v,w[-1]))for j,v in zip(S,w)))
    return tuple(out)
def codeband(lo,hi,e,k):
    # positive multiplier gain, independent additive uncertainty
    return (min((k-H-e)/lo,(k-H-e)/hi),max((k+H+e)/lo,(k+H+e)/hi),bool(k%2))
@lru_cache(None)
def menu_codes(P,I,e,Q):
    (c,b,a,*v),l,h=Q
    x,y=bounds(P,tuple(v));p,q=qrng(I,c,b,a)
    m=min(l*(x+p),h*(x+p));M=max(l*(y+q),h*(y+q))
    return {k:codeband(l,h,e,k) for k in range(round(m-e),round(M+e)+1)}
def assemble(P,R):
    # normal, linear coefficient, quadratic, constant, index, orientation, strict
    rows=[(a,Z,Z,b,None,0,x) for a,b,x in P]
    for i,((c,b,a,*v),_,_) in enumerate(R):
        for d in [1,-1]:
            rows.append((tuple(d*t for t in v),b*d,a*d,-c*d,i,d,False))
    return rows
def dependencies(P,R):
    mat=assemble(P,R)
    for ray in rays(tuple(t[0] for t in mat)):
        c=b=a=Z;obs=[];fixed=False
        for j,w in ray:
            v,p,q,h,i,t,strict=mat[j]
            c+=w*h;b+=w*p;a+=w*q
            if i!=None:obs.append((i,t*w))
            fixed|=strict
        yield (b,a,c,tuple(obs),fixed,ray)
def term(w,band):return w*band[1 if w>0 else 0]
def level(dep,B,K):
    b,a,c,S,op,_=dep
    for i,w in S:
        t=B[i][K[i]];c+=term(w,t);op|=t[2]
    return c,op
def kind(I,b,a):
    if not a:return 'affine'
    if (b+2*a*I[0])*(b+2*a*I[1])>=0:return 'monotone'
    if a>0:return 'convex'
    return 'peak'
def cut(I,b,a,z,strict):
    # true exactly if this inequality by itself leaves two nonempty sides
    edge=max(qr(0,b,a,s) for s in I);top=-b*b/(4*a)
    return edge<z<=top if strict else edge<=z<top
def screen(P,I,e,R):
    bands=tuple(menu_codes(P,I,e,q) for q in R)
    stat=Counter();bad=[];inventory=[]
    for dep in dependencies(P,R):
        b,a,c,S,op,ray=dep
        t=kind(I,b,a);stat[t]+=1
        inventory.append([ray,b,a,t])
        if t!='peak':continue
        assert a<0
        worst=c+sum(min(term(w,v) for v in bands[i].values()) for i,w in S)
        best=c+sum(max(term(w,v) for v in bands[i].values()) for i,w in S)
        edge=max(qr(0,b,a,s) for s in I);top=-b*b/(4*a)
        record=dict(ray=ray,terms=S,b=b,a=a,constant=c,lo=worst,hi=best,
                    vertex=-b/(2*a),margin=worst-top)
        if worst>top or best<edge:
            record['status']='range'
        else:
            ids=tuple(dict.fromkeys(i for i,w in S));count=0;witness=None
            for k in product(*(bands[i] for i in ids)):
                count+=1
                z,s=level(dep,bands,dict(zip(ids,k)))
                if cut(I,b,a,z,s):witness=[ids,k,z,s];break
            record.update(status='local' if not witness else 'unresolved',tested=count,witness=witness)
        bad.append(record)
    st='shape'
    for k in ('range','local','unresolved'):
        if any(r['status']==k for r in bad):st=k
    return dict(shape=dict(stat),stage=st,peaks=bad,inventory=inventory,
                codes=[[min(v),max(v)]for v in bands])
def synthetic(n=(1,2,3),w=2,pair=F(3,2),beta=F(25,24),quad=F(1,4)):
    P=prior(n,F(w),pair);I=(-O,O);e=F(1,20)
    R=tuple((tuple(map(F,a)),O,O) for a in
            [(2,1,0,1,-1,0),(2,1,quad,0,1,-1),(2,1,0,-beta,0,1)])
    return P,I,e,R
def broken():
    P=prior((1,1,-2),F(3,64),F(1,32))
    R=tuple((tuple(map(F,r)),O,O) for r in
       [(0,8,0,8,0,0),(0,0,8,0,8,0),(0,8,0,0,0,8),(-F(1,3),F(1,6),0,-F(1,6),-F(1,6),-F(1,6))])
    return P,(Z,O),Z,R
def development():
    res={}
    for k,args in [('orig',synthetic()),('sum',synthetic((1,1,1))),('given-gap',broken()),
                   ('bend',synthetic((1,-2,1),F(359,400))),('touch',synthetic((1,-2,1),F(9,10))),
                   ('right',synthetic((1,-2,1),F(91,100)))]:
        t=screen(*args);res[k]=t;print(k,t['shape'],t['stage'],t['codes'],[(a['margin'],a['status']) for a in t['peaks']][:5])
    assert res['orig']['shape']==dict(affine=146,monotone=64)
    assert sorted(p['margin'] for p in res['sum']['peaks'])==[F(1,10),F(391,2400)]
    put('Catalogue35.json',res)
if __name__=='__main__':development()
