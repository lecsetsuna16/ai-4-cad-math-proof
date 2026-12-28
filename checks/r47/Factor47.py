"""Task-field certificate search for a restricted polynomial input language.
Sparse rational terms and unit cubes only. No labels, file identity or answer table are used."""
import json,math,sys,csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from functools import reduce
if not __debug__:raise RuntimeError()
def add(p,e,k):
    if not k:return
    y=p.get(e,0)+k
    if y:p[e]=y
    elif e in p:del p[e]
def read(z):return {tuple(map(int,e)):F(a)for e,a in z.items() if F(a)}
def show(p):return {''.join(map(str,e)):str(a)for e,a in sorted(p.items())}
def value(p,x):
    return sum(a*math.prod(t**k for k,t in zip(e,x)if k)for e,a in p.items())
def support(p):
    return [j for j,es in enumerate(zip(*p))if max(es)>0]
def der(p,i):
    return {tuple(y-(r==i)for r,y in enumerate(e)):c*e[i]for e,c in p.items()if e[i]}
def size(p):return sum(abs(x)for x in p.values())
def lips(p):return sum(abs(x)*sum(e)for e,x in p.items())
def lin(a):
    o=(0,)*(len(a)-1);q={}
    for i,x in enumerate(a):
        if x:q[tuple(int(t==i)for t in range(len(o)))]=F(x)
    return q
def div(p,g,i):
    # Monic division in axis i. Other coefficients may depend on all remaining axes.
    u=tuple(int(j==i)for j in range(len(next(iter(g)))))
    r=p.copy();q={}
    while r:
        e=max(r,key=lambda e:e[i])
        if e[i]==0:return None
        shift=tuple(a-b for a,b in zip(e,u))
        k=r[e]/g[u];add(q,shift,k)
        for a,y in g.items():add(r,tuple(x+b for x,b in zip(a,shift)),-y*k)
    return q
def candidates(d):
    for a in product(range(-3,4),repeat=d):
        if not any(a) or next(x for x in a if x)<0:continue
        for c in range(-5,6):
            if math.gcd(*a,c)>1:continue
            if c+sum(min(t,0)for t in a)<0<c+sum(max(t,0)for t in a):yield lin(a+(c,))
def find(p):
    L=[]
    d=len(next(iter(p)))
    for f in candidates(d):
        if max(map(sum,p))<=1:break
        i=support(f)[0]
        if not any(e[i]for e in p):continue
        k=0
        while (t:=div(p,f,i))is not None:
            p=t;k+=1
        if k:L.append((f,k))
    if support(p):L.append((p,1));p={(0,)*d:F(1)}
    return L,next(iter(p.values()))
def searchpoint(q,other,d):
    S=support(q)
    # Interior rational pivot with non-dyadic active entries and transverse crossing.
    trials=[F(1,3),F(2,3),F(1,5),F(4,5),F(1,7),F(6,7)]
    for i in S:
        if max(e[i]for e in q)>1:continue
        for r in product(trials,repeat=d-1):
            x=list(r);x.insert(i,0);v=value(der(q,i),x)
            if not v:continue
            x[i]=-value(q,x)/v
            if not 0<x[i]<1:continue
            if len(S)>1 and x[i].denominator.bit_count()==1:continue
            if all(value(der(q,j),x)for j in S) and all(value(g,x)for g in other):return x
    return None
def design(obj):
    p=read(obj['poly']);q=read(obj['den']);d=obj['dimension']
    assert all(len(e)==d for e in [*p,*q])and p and q
    lower=q.get((0,)*d,F(0))-sum(max(-a,0)for e,a in q.items()if any(e))
    if lower<=0:return {'status':'no denominator certificate'}
    L,constant=find(p)
    fixed=[F(0)]*d;adaptive=F(0)
    out=[]
    for i,(f,k)in enumerate(L):
        S=support(f)
        row=dict(f=show(f),multiplicity=k,support=S,bound=str(size(f)),lip=str(lips(f)))
        if not k%2:
            row['kind']='even';out.append(row);continue
        pivot=searchpoint(f,[g for j,(g,_)in enumerate(L)if i!=j],d)
        if pivot is None:return {'status':'missing pivot'}
        row['pivot']=list(map(str,pivot))
        if len(S)==1 and pivot[S[0]].denominator.bit_count()==1:
            assert max(map(sum,f))==1
            row['kind']='aligned'
        else:
            row['kind']='moving'
            for j in S:fixed[j]=max(fixed[j],F(1,k))
            adaptive=max(adaptive,F(len(S),k))
        out.append(row)
    return dict(status='certified',constant=str(constant),denLower=str(lower),factors=out,
                fields=list(map(str,fixed)),fixed=str(sum(fixed)),adaptive=str(adaptive))
def evalcell(f,bits):
    X=[F(int('0'+p,2),1<<len(p))for p in bits]
    s=value(f,X)
    r=sum(size(der(f,j))/F(1<<len(bits[j]))for j in support(f))
    return s-r,s+r
def query(z,bits):
    sign=1 if F(z['constant'])>0 else -1
    for r in z['factors']:
        if r['kind']=='even':continue
        f=read(r['f']);S=r['support']
        lo,hi=evalcell(f,bits)
        # Zero is impossible under a strictly positive hard gap; inclusive cuts are sufficient.
        if lo>=0:continue
        if hi<=0:sign=-sign;continue
        if r['kind']=='aligned':
            j=S[0];t=F(r['pivot'][j]);d=1<<len(bits[j]);u=int('0'+bits[j],2)
            if F(u+1,d)<=t or F(u,d)>=t:
                sign*=1 if (F(u,d)>=t)==(value(der(f,j),[0]*len(bits))>0)else -1
                continue
        return min(S,key=lambda i:(len(bits[i]),i))
    return 'pass' if sign<0 else 'reject'
def run():
    src=json.loads(Path('Polys47.json').read_bytes())
    out={n:design(x)for n,x in src.items()}
    for n,r in out.items():
        print(n,r['status'],r.get('fields'),r.get('fixed'),r.get('adaptive'))
    Path('Supports47.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':run()
