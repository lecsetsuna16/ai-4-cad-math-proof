"""R35 audit using support planes of box - H(prior), NOT a lifted circuit catalogue.
Integers only after compilation. This is an offline verification of previously seen data."""
from fractions import Fraction as Q
from itertools import product,combinations
from math import gcd,lcm,prod
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
if not __debug__:raise RuntimeError('assertions required')
h=Q(1,2);O=Q(1);g=Q(3,5);e=Q(1,20)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def neg(a):return tuple(-x for x in a)
def cross(a,b):
    x,y,z=a;p,q,r=b
    return y*r-z*q,z*p-x*r,x*q-y*p
def prim(a):
    m=lcm(*(v.denominator for v in a))
    r=tuple(int(x*m)for x in a);z=gcd(*r)
    if z:return tuple(v//z for v in r)
def even(x):
    n,r=divmod(x.numerator,x.denominator)
    return n+int(2*r>x.denominator or 2*r==x.denominator and n%2)
E=[(1,0,0),(0,1,0),(0,0,1)]
T=[(a,Q(b))for A,b in zip(E+[(1,-1,0),(0,1,-1),(-1,0,1),(1,2,3)],[1]*3+[Q(3,2)]*3+[2]) for a in (A,neg(A))]
def vertices(rows):
    # integer Cramer numerators
    M=[]
    for a,b in rows:
        m=lcm(*(Q(x).denominator for x in (*a,b)))
        M.append((tuple(int(x*m) for x in a),int(m*b)))
    V=set()
    for (a,p),(b,q),(c,r) in combinations(M,3):
        x=cross(b,c);m=dot(a,x)
        if not m:continue
        y=cross(c,a);z=cross(a,b)
        N=tuple((1 if m>0 else -1)*(p*i+q*j+r*k)for i,j,k in zip(x,y,z));d=abs(m)
        if all(dot(n,N)<=d*s for n,s in M):V.add(tuple(Q(t,d)for t in N))
    return sorted(V)
V=vertices(T)
def alpha(y):return (3+8*y-4*y*y)/(4+4*y)
def menu():
    d=json.loads(Path('Sheet35.json').read_text())
    assert d['mesh']==4 and Q(d['eta_um'])==e and Q(d['gap'])==g and d['tau']==5
    assert Q(d['width'])==2 and d['plane']==[1,2,3] and Q(d['pair'])==Q(3,2)
    r=Q(d['rho_um'],d['length_um']);G=r+Q(d['guard_um'],d['length_um'])
    assert r==Q(1,1000) and G==Q(11,1000) and r<Q(d['flat'])<Q(d['halfwidth'])
    assert Q(d['cap'])<=O/16-r and Q(d['halfwidth'])<=O/16-r and d['scale']==1
    cx,cy,R=map(Q,d['circle']);p,q=map(Q,d['cut'])
    rows={i:tuple(map(Q,v)) for i,v in d['features']};M={i:[]for i in rows}
    assert all(abs(i-j)*O/16>=2*Q(d['halfwidth'])for i,j in combinations(rows,2))
    jobs=0
    for i,j in product(range(1,16),repeat=2):
        x=Q(i,16);y=Q(j,16)
        if min(x,y,1-x,1-y)<=G or x+G>=p and y+G>=q:continue
        if max(0,abs(cx-x)-G)**2+max(0,abs(cy-y)-G)**2<=R**2:continue
        if i in M:M[i].append(j)
        jobs+=1
    assert jobs==200
    for a,b,c,*r0 in rows.values():
        assert a==2 and b==1 and 0<=c<=h
        assert all(abs(dot(v,r0))<2 for v in V)
    return rows,M
@lru_cache(None)
def gain(j):
    v=Q(j,16)
    W=[alpha(v+i*Q(1,1000)) for i in (-1,0,1)]
    return min(W),max(W)
def ends(j,k):
    a,b=gain(j)
    return min((k-h-e)/t for t in (a,b)),max((k+h+e)/t for t in (a,b))
def planes(H):
    # Any sum-facet contains two independent generating directions.
    # Edge directions of the transformed prior arise from two active constraints.
    U={prim(tuple(dot(row,cross(x,y)) for row in H)) for (x,_),(y,_) in combinations(T,2)}
    U.discard(None)
    D=sorted(U|set(E));N=set()
    for a,b in combinations(D,2):
        x=prim(cross(a,b))
        if x:N.update([x,neg(x)])
    P=[tuple(-dot(q,v)for q in H) for v in V]
    for n in sorted(N):
        scores=[dot(n,v)for v in P];z=max(scores)
        F=[p for p,s in zip(P,scores) if s==z]
        G=[sub(x,F[0]) for x in F[1:]]+[x for x,j in zip(E,n)if not j]
        if any(any(cross(u,v))for u,v in combinations(G,2)):yield n,z
def dval(R,s):return tuple(a+b*s+c*s*s for a,b,c,*_ in R)
def at(R,s,v):return tuple(dot(r[3:],v)+c for r,c in zip(R,dval(R,s)))
def witness(R,S,K,s):
    I=list(T)
    for r,j,k,t in zip(R,S,K,dval(R,s)):
        a,b=ends(j,k);n=r[3:];I.extend([(n,b-t),(neg(n),t-a)])
    X=vertices(I);assert X
    v=tuple(sum(i)/len(i)for i in zip(*X))
    assert all(dot(n,v)<=r for n,r in T)
    report=[]
    for y,j,k in zip(at(R,s,v),S,K):
        l,r=gain(j);m=max(l,min(r,k/y)) if y else l
        t=max(-e,min(e,k-m*y))
        assert even(m*y+t)==k
        report.append((y,m,t))
    return [s,v,report]
def missing(rows,M,X):
    a=all(rows[i][3]!=1 for i in X)
    b=all(rows[i][4]!=1 for i in X)
    L=[]
    for s in [-g,g]:
        t=(12*s/13,-s,0) if a else ((0,s,-s)if b else (-s,0,s))
        assert all(dot(n,t)<=z for n,z in T)
        Z={}
        for i in X:
            v=at([rows[i]],s,t)[0]
            base=2+rows[i][2]*s*s
            for j in M[i]:
                f=alpha(Q(j,16))
                assert abs(f*(base-v))<=e
                Z[i,j]=even(base*f)
        L.append(Z)
    assert L[0]==L[1]
def qmin(a,b,l,r):
    f=lambda x:a*x*x+b*x
    z=[f(l),f(r)]
    if a>0 and l<-Q(b,2)/a<r:z.append(f(-Q(b,2)/a))
    return min(z)
def audit(rows,M,X):
    R=[rows[i]for i in X];H=[r[3:]for r in R]
    assert dot(H[0],cross(H[1],H[2]))
    # A scalar code must meet both sides; compute its outer range independently.
    B=[]
    for i,r in zip(X,R):
        s=dot;L=min(dot(r[3:],v)for v in V)+dval([r],g)[0];U=max(dot(r[3:],v)for v in V)+dval([r],-g)[0]
        D=[]
        for j in M[i]:
            v,w=gain(j)
            for k in range(even(min(L*v,L*w)-e),even(max(U*v,U*w)+e)+1):D.append((j,k,*ends(j,k)))
        B.append(D)
    checks=[]
    for n,z in planes(H):
        a=sum(q*r[2] for q,r in zip(n,R));b=sum(n);c=2*b-z
        minside=max(qmin(a,b,-O,-g),qmin(a,b,g,O))+c
        atboth=max(a*g*g-b*g,a*g*g+b*g)+c
        assert atboth>=minside
        raw=[[(v*(u if v>0 else l),bool(v and k%2))for j,k,l,u in D]for v,D in zip(n,B)]
        # one rational scale per plane. A strict face discards equality only.
        L=lcm(minside.denominator,atboth.denominator,*(y.denominator for D in raw for y,_ in D))
        P=[[int(y*L) for y,_ in D]for D in raw]
        flags=[[o for _,o in D]for D in raw]
        A=int(minside*L);F=int(atboth*L)
        if sum(min(t)for t in P)>F:continue
        checks.append((P,flags,A,F,n))
    # Nonnegative (or nonpositive) normals test monotone endpoint domination.
    checks.sort(key=lambda x: (min(x[-1])<0<max(x[-1]),-sum(v!=0 for v in x[-1])))
    hits={};residual=set();mono=set();ok=0
    for ia,ib,ic in product(*[range(len(D))for D in B]):
        q=(ia,ib,ic)
        J=tuple(B[i][j][0] for i,j in enumerate(q))
        if J in hits:continue
        endpoint=True
        for (D,Z,A,F,n) in checks:
            if min(n)<0<max(n):mono.add(J)
            v=D[0][ia]+D[1][ib]+D[2][ic]
            strict=Z[0][ia] or Z[1][ib] or Z[2][ic]
            if v<A or (strict and v==A):break
            if v<F or (strict and v==F):endpoint=False
        else:
            mono.add(J)
            if endpoint:hits[J]=tuple(B[i][j][1] for i,j in enumerate(q))
            else:residual.add(J)
    residual-=hits.keys()
    assert not residual,('further whole-side check needed',len(residual))
    sample=[]
    for S,K in sorted(hits.items()):
        sample.append(dict(j=S,k=K,pair=[witness(R,S,K,s) for s in (-g,g)]))
    count=prod(len(M[i]) for i in X)
    return dict(types=X,count=count,domination_left=len(mono),failure=len(hits),safe=count-len(hits),
        unresolved=len(residual),planes=len(list(planes(H))),pruned_checks=len(checks),pairs=sample)
def main():
    rows,M=menu();R=[];omit=0
    total=0
    for X in combinations(rows,3):
        n=prod(len(M[i])for i in X);total+=n
        types=[sorted(i for i in X if key(rows[i])) for key in
               [lambda r:r[3]==1,lambda r:r[4]==1,lambda r:r[5]==1]]
        if not all(types):missing(rows,M,X);omit+=n
        else:
            t=audit(rows,M,tuple(t[0] for t in types));R.append(t)
            print({k:v for k,v in t.items() if k!='pairs'},flush=True)
    safe=sum(t['safe']for t in R)
    assert len(R)==6 and omit==31554 and total==46944
    print('total',total,'safe',safe,'ambiguous',total-safe)
    rr=[rows[i] for i in [3,9,13]]
    sample={}
    for j in [8,1]:
        z=[]
        for s in [-g,g]:
            y=at(rr,s,(-2*O/5,2*O/5,0))
            x=[i*alpha(Q(j,16))+(-e if s>0 else e)for i in y]
            z.append((x,list(map(even,x))))
        sample[j]=z
    assert sample[1][0][1]==sample[1][1][1]==[1,2,2] and sample[8][0][1]!=sample[8][1][1]
    out=dict(sites=M,total=total,missing=omit,safe=safe,ambiguous=total-safe,full=R,baseline=sample)
    Path('Audit36.json').write_text(json.dumps(out,default=str,indent=1))
if __name__=='__main__':main()
