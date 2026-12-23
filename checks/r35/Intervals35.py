"""Exact algebraic intervals and vertex-cut test. Root and cap logic adapted from Project34."""
from Core35 import *
from math import gcd,lcm,isqrt
import gzip
@lru_cache(None)
def roots(c,b,a):
    if not a:return (-c/b,) if b else ()
    k=lcm(c.denominator,b.denominator,a.denominator)
    C,B,A=map(int,(c*k,b*k,a*k));d=gcd(A,B,C)*(1 if a>0 else -1)
    A//=d;B//=d;C//=d
    m=B*B-4*A*C
    if m<0:return ()
    if m==isqrt(m)**2:
        return tuple(sorted(set(F(-B+t*isqrt(m),2*A) for t in (-1,1))))
    return ((A,B,C,-1),(A,B,C,1))
@lru_cache(None)
def enclose(x,k):
    if not isinstance(x,tuple):return x,x
    a,b,c,t=x; d=1<<k; j=isqrt((b*b-4*a*c)*d*d)
    q=F(-b*d+t*j,2*a*d);e=F(t,2*a*d)
    return (q,q+e) if t==1 else (q+e,q)
@lru_cache(None)
def cmp(x,y):
    if x==y:return 0
    # Unique primitive irreducible and index imply equal roots already matched.
    k=12
    while True:
        a,b=enclose(x,k);l,r=enclose(y,k)
        if b<l:return -1
        if r<a:return 1
        k*=2
def textval(x):
    return 'r('+','.join(map(str,x))+')' if isinstance(x,tuple) else str(x)
def display(P):
    return [('[' if a else '(')+textval(l)+','+textval(r)+(']' if b else ')') for l,a,r,b in P]
def cap(P,Q):
    out=[]
    for (x,a,y,b),(p,c,q,d) in product(P,Q):
        i=cmp(x,p);j=cmp(y,q)
        l,e=(p,c) if i<0 else (x,a) if i>0 else (x,a and c)
        r,f=(y,b) if j<0 else (q,d) if j>0 else (y,b and d)
        if cmp(l,r)<0 or l==r and e and f:out.append((l,e,r,f))
    return out
def unit(I):return [(I[0],True,I[1],True)]
@lru_cache(None)
def allowed(I,c,b,a,strict):
    # Adapted from Project34. Intersect with I, not an inferred history hull.
    R=[t for t in roots(c,b,a) if cmp(t,I[0])>=0 and cmp(t,I[1])<=0]
    cuts=[I[0]]+[t for t in R if t not in I]+[I[1]]
    yes=[]
    def add(l,e,r,f):
        if yes and yes[-1][2]==l and (e or yes[-1][3]):
            x,t,_,_=yes.pop();yes.append((x,t,r,f))
        else:yes.append((l,e,r,f))
    def ok(x):
        v=c+b*x+a*x*x
        return v>0 or v==0 and not strict
    for i,t in enumerate(cuts):
        if i:
            p=cuts[i-1];k=12
            while enclose(p,k)[1]>=enclose(t,k)[0]:k*=2
            if ok((enclose(p,k)[1]+enclose(t,k)[0])/2):add(p,False,t,False)
        if (not strict if t in R else ok(t)):add(t,True,t,True)
    return tuple(yes)


def model(P,I,e,R):
    C=list(dependencies(P,R));B=[menu_codes(P,I,e,q) for q in R]
    return C,B
def intersect(I,C,B,K):
    # Each inequality is h(s)<=Z or h(s)<Z. Check cheap rows first.
    P=unit(I)
    for d in C:
        b,a=d[:2];z,st=level(d,B,K)
        if not a and not b:
            if z<0 or (z==0 and st):return []
        else:
            P=cap(P,allowed(I,z,-b,-a,st))
            if not P:break
    return P
def total(args,save=None):
    P,I,e,R=args;C,B=model(*args)
    L=sorted(C,key=lambda d:(bool(d[1]),bool(d[0]),-len(d[3])))
    out={};bad=[];both=[];ends=[]
    for k in product(*B):
        U=intersect(I,L,B,k)
        if not U:continue
        out[str(k)]=display(U)
        if len(U)>1:bad.append(k)
        if I[0]<0:
            a,b=-F(3,5),F(3,5)
            if cap(U,[(I[0],True,a,True)]) and cap(U,[(b,True,I[1],True)]):both.append(k)
            if cap(U,[(a,True,a,True)]) and cap(U,[(b,True,b,True)]):ends.append(k)
    if save: Path(save).write_bytes(gzip.compress(json.dumps(out,sort_keys=True,indent=1).encode(),mtime=0))
    return dict(box=math.prod(map(len,B)),reachable=len(out),split=len(bad),conflicts=len(both),end_conflicts=len(ends),
                gap_first=bad[:1],key=out.get(str((1,3,2))))
def bridge(args,one=True):
    # A noninterval projection exists iff some violated peak has feasible
    # points on both sides for the same complete code. Prune prefixes
    # using only those circuits whose support has been paid for.
    P,I,e,R=args;C,B=model(*args)
    Q=[(d,set(i for i,w in d[3])) for d in C]
    counts=Counter();found=[]
    cache={}
    def visit(order,pos,K,M):
        key=tuple(sorted(K.items()))
        if key not in cache:
            C0=[d for d,S in Q if S<=K.keys()]
            cache[key]=intersect(I,C0,B,K)
        U=cache[key];counts['prefixes']+=1
        if not U or not (cmp(U[0][0],M)<0 and cmp(U[-1][2],M)>0):
            counts['pruned']+=1;return None
        if pos==len(order):
            counts['leaves']+=1
            assert not cap(U,[(M,True,M,True)])
            return (tuple(K[i] for i in range(len(R))),display(U))
        j=order[pos]
        for k in B[j]:
            K[j]=k
            ans=visit(order,pos+1,K,M)
            del K[j]
            if ans:return ans
        return None
    for d,J in Q:
        b,a=d[:2]
        if kind(I,b,a)!='peak':continue
        v=-b/(2*a);A=sorted(J);order=sorted(set(range(len(R)))-J,key=lambda i:len(B[i]))
        for k in product(*(B[i] for i in A)):
            prefix=dict(zip(A,k));counts['tested_local']+=1
            val,op=level(d,B,prefix)
            if not cut(I,b,a,val,op):continue
            counts['local_cuts']+=1
            ans=visit(order,0,prefix,v)
            if ans:
                found.append(dict(support=A,ray=d[-1],vertex=v,report=ans[0],projection=ans[1]))
                if one:return dict(stats=dict(counts),gap=found)
    return dict(stats=dict(counts),gap=found)
def main():
    cases={'orig':synthetic(),'sum':synthetic((1,1,1)),
           'bend':synthetic((1,-2,1),F(359,400)),'touch':synthetic((1,-2,1),F(9,10)),
           'right':synthetic((1,-2,1),F(91,100)),'given-gap':broken()}
    out={}
    for name,args in cases.items():
        o=bridge(args)
        if name!='given-gap':
            r=total(args,'Full35-'+name+'.json.gz')
            assert bool(r['split'])==bool(o['gap'])
            o['all']=r
        else:
            C,B=model(*args);o['zero']=display(intersect(args[1],C,B,(0,)*4))
        out[name]=o;print(name,o.get('all',o.get('zero')),o['stats'])
    put('Evidence35.json',out)
if __name__=='__main__':main()
