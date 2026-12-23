"""Independent exact FM audit. No ray inventory or search code.
Uses rational input, integer elimination, strict flags. Event arithmetic
adapted from Circuits34 for [-1,1]. Rows are a*t <= b2*s^2+b1*s+b0."""
from fractions import Fraction as R
from math import gcd,lcm,isqrt
from itertools import product
from functools import lru_cache
import json,gzip
from pathlib import Path
if not __debug__:raise RuntimeError("need asserts")
Z=R(0);O=R(1)
def primitive(v):
    m=lcm(*(t.denominator for t in v));a,b,c=(int(t*m) for t in v)
    h=gcd(a,b,c) or 1
    return a//h,b//h,c//h
@lru_cache(None)
def zeroes(t):
    a,b,c=t
    if not a:return (R(-c,b),) if b else ()
    if a<0:return zeroes((-a,-b,-c))
    D=b*b-4*a*c
    if D<0:return ()
    q=isqrt(D)
    if q*q==D:return (R(-b-q,2*a),R(-b+q,2*a))
    return ((a,b,c,-1),(a,b,c,1))
@lru_cache(None)
def bracket(x,m):
    if isinstance(x,R):return (x,x)
    a,b,c,s=x;d=isqrt((b*b-4*a*c)*m*m)
    n=-b*m+s*d
    return min(R(n,2*a*m),R(n+s,2*a*m)),max(R(n,2*a*m),R(n+s,2*a*m))
def accepts(g,real,near):
    for (a,b,c),strict in g:
        if real in zeroes((a,b,c)):v=0
        else:v=(a*near+b)*near+c
        if v<0 or strict and not v:return False
    return True
def show(x):return str(x) if isinstance(x,R) else 'r(%d,%d,%d,%d)'%x
def sides(S):
    # Test every boundary separately. At an irrational root, any other
    # polynomial has the sign of its neighbour unless it vanishes there.
    events={-O,O}
    for t,_ in S: events.update(zeroes(t))
    m=1000
    while True:
        Q=sorted(events,key=lambda x:bracket(x,m)[0])
        if all(bracket(x,m)[1]<bracket(y,m)[0] for x,y in zip(Q,Q[1:])):break
        m*=1000
    Q=Q[Q.index(-O):Q.index(O)+1]
    P=[];start=None;last=None
    for i,t in enumerate(Q):
        if i==0:r=-O
        else:r=(bracket(Q[i-1],m)[1]+bracket(t,m)[0])/2
        for l,u,b,point in ([] if i==0 else [(Q[i-1],t,False,r)])+[(t,t,True,t)]:
            if accepts(S,point,r):
                if start is None:start=('['if b else '(')+show(l)
                last=show(u)+(']'if b else ')')
            elif start!=None:
                P.append(start+','+last);start=None
    if start!=None:P.append(start+','+last)
    return P

def row(a,q,strict):
    v=tuple(map(R,(*a,*q)));g=lcm(*(t.denominator for t in v))
    return tuple(int(t*g)for t in v)+(strict,)
def extrema(t):
    # min and max on [-1,1]
    a,b,c=t;v=[a+b+c,a-b+c]
    if a and abs(b)<2*abs(a):v.append(R(4*a*c-b*b,4*a))
    return min(v),max(v)
def insert(D,v,op):
    # Normalize left coefficients and nonconstant part, keep tightest RHS
    g=gcd(*v[:-1])
    if not g:
        if v[-1]<0 or not v[-1] and op:raise ValueError('empty')
        return
    k=tuple(x//g for x in v[:-1]);c=R(v[-1],g)
    if k not in D or c<D[k][0] or c==D[k][0] and op:
        D[k]=c,op
def elim(rows):
    P=[];N=[];D={}
    for a,*v,op in rows:
        if not a:insert(D,v,op)
        elif a>0:P.append((a,v,op))
        else:N.append((-a,v,op))
    for (a,y,b),(c,z,d) in product(P,N):
        insert(D,tuple(c*u+a*w for u,w in zip(y,z)),b or d)
    out=[]
    for v,(c,op) in D.items():
        if not any(v[:-2]):
            l,h=extrema((*v[-2:],c))
            if h<0 or (h==0 and op):raise ValueError('empty')
            if l>0 or (l==0 and not op):continue
        out.append(tuple(x*c.denominator for x in v)+(c.numerator,op))
    return out
def project(rows):
    try:
        for _ in range(3):rows=elim(rows)
    except ValueError as e:
        if str(e)!='empty':raise
        return []
    S={(primitive(v),q) for *v,q in rows}
    return sides(S)
def recheck(name,n,r,positions=None,expect=None,order=None,e=R(11,20),just=False):
    G=[(1,0,0),(0,1,0),(0,0,1),(1,-1,0),(0,1,-1),(-1,0,1),n]
    A=[row([x*t for x in a],(0,0,c),False)for a,c in zip(G,[1]*3+[R(3,2)]*3+[r]) for t in (-1,1)]
    M=[]
    if not positions: positions=[(O,O)]*3
    if order is None:order=[((1,-1,0),0),((0,1,-1),R(1,4)),((-R(25,24),0,1),0)]
    for (v,c),(lo,hi) in zip(order,positions):
        # generous box from |u|,|v|,|w|<=1, s in [-1,1].
        ks={}
        for k in range(-2,7):
            low=min((k-e)/lo,(k-e)/hi)
            high=max((k+e)/lo,(k+e)/hi)
            ks[k]=[row(v,(-c,-1,high-2),bool(k%2)),row([-u for u in v],(c,1,2-low),bool(k%2))]
        M.append(ks)
    found={}
    for K in product(*M):
        val=project(A+sum((m[k]for m,k in zip(M,K)),[]))
        if val:found[str(K)]=val
    if just:return found
    if expect is None:expect=json.loads(gzip.decompress(Path('Full35-'+name+'.json.gz').read_bytes()))
    assert found==expect,[(k,found.get(k),expect.get(k)) for k in set(found)|set(expect)if found.get(k)!=expect.get(k)][:3]
    print('FM matched',name,len(found),'records, split',sum(len(v)>1 for v in found.values()))
    return found
if __name__=='__main__':
    for name,n,r in [('orig',(1,2,3),2),('sum',(1,1,1),2),('bend',(1,-2,1),R(359,400)),
                    ('touch',(1,-2,1),R(9,10)),('right',(1,-2,1),R(91,100))]:
        recheck(name,n,r)
