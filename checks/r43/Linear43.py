"""Strict rational projection. Rows are a0 + a1*w + ... <= 0 or < 0."""
from fractions import Fraction as F
from math import gcd,lcm
from functools import reduce
from itertools import product
if not __debug__:raise RuntimeError
def plus(a,b):return tuple(x+y for x,y in zip(a,b,strict=True))
def mul(a,t):return tuple(t*x for x in a)
def minus(a,b):return plus(a,mul(b,-1))
def val(v,x):return v[0]+sum(a*b for a,b in zip(v[1:],x,strict=True))
def typ(v):return tuple(map(F,v))
def ok(c,t):return c<0 if t else c<=0
def simple(rows):
    d={}
    for v,t,proof in rows:
        den=lcm(*(r.denominator for r in v));L=[int(a*den)for a in v]
        f=F(den,gcd(*L[1:]) or 1)
        u=mul(v,f)
        if not any(u[1:]):
            if ok(u[0],t):continue
            return [(u,t,proof)] if f==1 else [(u,t,{k:h*f for k,h in proof.items()})]
        key=u[1:]
        if key not in d or (u[0],t)>(d[key][0][0],d[key][1]):
            d[key]=(u,t,{k:h*f for k,h in proof.items()})
    return list(d.values())
def eliminate(S):
    P=[x for x in S if x[0][-1]>0];N=[x for x in S if x[0][-1]<0]
    out=[(v[:-1],t,p)for v,t,p in S if not v[-1]]
    for (a,t,p),(b,u,q)in product(P,N):
        c,d=-b[-1],a[-1]
        m={k:h*c for k,h in p.items()}
        for k,h in q.items():m[k]=m.get(k,0)+d*h
        out.append((plus(mul(a[:-1],c),mul(b[:-1],d)),t or u,m))
    return simple(out)
def extrema(S,x):
    lo=hi=None
    for a,t,p in S:
        if not a[-1]:continue
        b=-val(a[:-1],x)/a[-1]
        if a[-1]<0:
            if lo is None or (b,t)>(lo[0],lo[1]):lo=(b,t,p)
        elif hi is None or (b,not t)<(hi[0],not hi[1]):hi=(b,t,p)
    assert lo and hi,'finite boxes expected'
    return lo,hi
def impossible(S):
    return next((p for v,t,p in S if not any(v[1:])and not ok(v[0],t)),None)
def result(rows):
    n=len(next(iter(rows.values()))[0])-1
    S=simple([(a,t,{i:F(1)})for i,(a,t)in rows.items()])
    layers=[]
    for _ in range(n):
        p=impossible(S)
        if p:return dict(empty=p)
        layers.append(S)
        S=eliminate(S)
    p=impossible(S)
    if p:return dict(empty=p)
    L,U=extrema(layers[-1],[])
    def lift(w):
        x=[w]
        for T in reversed(layers[:-1]):
            a,b=extrema(T,x)
            x.append((a[0]+b[0])/2)
        assert all(ok(val(v,x),t)for v,t in rows.values())
        return x
    point=lift((L[0]+U[0])/2)
    # Endpoint representatives in the closure. They need not be real messages.
    def close(w):
        x=[w]
        for T in reversed(layers[:-1]):
            a,b=extrema(T,x);x.append((a[0]+b[0])/2)
        assert all(val(v,x)<=0 for v,t in rows.values())
        return x
    return dict(range=[L[0],U[0],L[1],U[1]],dual=[L[2],U[2]],point=point,
                tips=[close(L[0])if L[1]else lift(L[0]),close(U[0])if U[1]else lift(U[0])])
def fiber(rows,w):
    n=len(next(iter(rows.values()))[0])
    v=(F(-w),F(1))+(F(0),)*(n-2)
    return result(dict(rows,fixUp=(v,False),fixLow=(mul(v,-1),False)))
def interval(res):
    if 'empty'in res:return '-'
    a,b,x,y=res['range']
    return ('('if x else '[')+str(a)+','+str(b)+(')'if y else ']')
def crossing(A,B):
    if 'empty'in A or 'empty'in B:return None
    a,b,la,ha=A['range'];c,d,lc,hc=B['range']
    t=(max(a,c)+min(b,d))/2
    if all((l<t or (l==t and not tl))and(t<r or(t==r and not tr))
           for l,r,tl,tr in (A['range'],B['range'])):return t
    return None
