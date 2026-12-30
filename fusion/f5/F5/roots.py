"""Univariate exact sign isolation. An isolated root can be irrational."""
from algebra import *
from functools import lru_cache
def div(a,b):
    a=clean(a);b=clean(b);q=[Z]*max(0,len(a)-len(b)+1)
    assert b
    while len(a)>=len(b):
        i=len(a)-len(b);z=a[-1]/b[-1];q[i]=z
        a=sub(a,[Z]*i+scale(b,z))
    return q,a
def gcd(a,b):
    a,b=clean(a),clean(b)
    while b:a,b=b,div(a,b)[1]
    return scale(a,O/a[-1])if a else []
@lru_cache(maxsize=2048)
def sturm(t):
    a=clean(t)
    if len(a)<=1:return []
    a=div(a,gcd(a,deriv(a)))[0]
    r=[a,deriv(a)]
    while len(r[-1])>1:
        t=div(r[-2],r[-1])[1]
        if not t:break
        r.append(scale(t,-O/abs(t[-1])))
    return r
def signlim(f,t,sg):
    f=list(f);m=1
    while f:
        p=val(f,t)
        if p:return m*(1 if p>0 else -1)
        f=deriv(f);m*=sg
    raise ValueError('zero_sturm_entry')
def count(f,l,h):
    S=sturm(tuple(f))
    def changes(t,u):
        a=[signlim(p,t,u)for p in S]
        return sum(a!=b for a,b in zip(a,a[1:]))
    return changes(l,1)-changes(h,-1)
def isolate(f,bits):
    if len(f)<=1:return []
    def subinterval(a,b,k):
        n=count(f,a,b)
        if not n:return []
        if k>=bits and n==1 and val(f,a) and val(f,b) and a>0 and b<1:return [(a,b)]
        req(k<=bits+90,'root_separation_limit')
        c=(a+b)/2
        return subinterval(a,c,k+1)+([] if val(f,c)else [(c,c)])+subinterval(c,b,k+1)
    return ([]if val(f,Z)else [(Z,Z)])+subinterval(Z,O,0)+([]if val(f,O)else [(O,O)])
def mult(P,l,h):
    m=0
    while P and ((not val(P,l)) if l==h else count(P,l,h)):
        m+=1
        if l!=h:P=gcd(P,deriv(P))
        else:P=deriv(P)
    return m
def power_curve(C):return [power(list(v),O)for v in zip(*C)]
def onarc(C,x,y):
    a,b,w=power_curve(C)
    D=gcd(sub(a,scale(w,x)),sub(b,scale(w,y)))
    return not D or not val(D,Z)or not val(D,O)or count(D,Z,O)>0
def events(C,axes,bits):
    # One common root isolation per arc. Omit factors whose control values exclude zero.
    A=power_curve(C);f=[O];loc={};over=[]
    for k,T in enumerate(axes):
        for t in T:
            b=[p[k]-t*p[2]for p in C]
            if min(b)>0 or max(b)<0:continue
            w=sub(A[k],scale(A[2],t))
            if not w:over.append((k,t));continue
            loc[k,t]=w;f=mul(f,w)
    ev=[];intervals=[]
    R=isolate(f,bits)
    for i,(l,h)in enumerate(R):
        labels=[(k,t,mult(P,l,h))for (k,t),P in loc.items()if mult(P,l,h)]
        assert labels
        C0=[cast(C,l)]if l==h else restrict(C,l,h)
        ranges=[(min(t),max(t))for t in zip(*(un(w)for w in C0))]
        for k,r in over+[(a,b)for a,b,_ in labels]:ranges[k]=(r,r)
        ev.append(dict(t=[l,h],hit=labels,uv=ranges))
    for a,b in zip([Z]+[h for l,h in R],[l for l,h in R]+[O]):
        if b>a:intervals.append((a+b)/2)
        elif a==b and a not in (Z,O)and val(f,a):intervals.append(a)
    return dict(overlap=over,events=ev,samples=[(t,un(cast(C,t)))for t in intervals])
