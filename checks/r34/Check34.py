"""Independent checker for geometric upper/lower certificates. Imports no round software.
Checks complete sources for matching paths. Does not use selectors or simulated answers."""
import json
from fractions import Fraction as R
from itertools import product,combinations
from pathlib import Path
if not __debug__:raise RuntimeError("Disable -O")
def read(n):
    def f(x):
        if isinstance(x,list):return tuple(f(t)for t in x)
        if type(x)==dict:return {k:f(t) for k,t in x.items()}
        if type(x)==str:
            try:return R(x)
            except ValueError:pass
        return x
    return f(json.loads(Path(n+'.json').read_text(encoding='utf8')))
half=R(1,2)
def menu(d):
    a=2**d['depth'];w=d['width'];r=R(d['position_um'],d['size_um'])
    h=r+R(d['clearance_um'],d['size_um']);ox,oy,r0=d['circle'];u0,v0=d['corner']
    assert d['step_um']>0 and d['noise_um']>=0 and d['scale']>0
    assert r0>0 and 0<d['cap']<=R(1,a)-r and r<=d['flat']<w
    assert 0<ox-r0 and min(u0,v0)>0
    assert all(abs(x-y)>=2*w for (x,_),(y,_) in combinations(d['rows'],2))
    for x,q in d['rows']:
        assert d['cap']<=x-w<x+w<=1 and d['scale']*sum(map(abs,q))<R(9,2)
        assert q[1]>=0 and q[1]+2*q[2]>=0
    T={}
    for i,j in product(range(1,a),repeat=2):
        x=R(i,a);y=R(j,a)
        if x-h<=0 or y-h<=0 or x+h>=1 or y+h>=1: continue
        if x+h>=u0 and y+h>=v0:continue
        dx=ox-max(x-h,min(x+h,ox));dy=oy-max(y-h,min(y+h,oy))
        if dx*dx+dy*dy<=r0*r0:continue
        f=(0,)*6
        for X,t in d['rows']:
            if x==X:f=t
            else:assert abs(X-x)>=w+r
        def height(z):
            return (3+8*z-4*z*z)/(4+4*z)*d['scale']/d['step_um']
        span=[height(z) for z in (y-r,y+r,min(y+r,max(half,y-r)))]
        T[i,j]=(f,min(span),max(span))
    return T
def ok(d,x):
    s,u,v=x
    return 0<=s<=1 and max(abs(u),abs(v))<=1 and abs(u-d['prior']['sign']*v)<=d['prior']['width']
def opposite(d,x,y):
    return ok(d,x) and ok(d,y) and x[0]<=half-d['gamma'] and y[0]>=half+d['gamma']
def even(x):
    a,b=divmod(x.numerator,x.denominator)
    return a+int(2*b>x.denominator or 2*b==x.denominator and a%2)
def answer(d,t,z):
    row,l,h=t
    s,u,v=z
    k=sum(r*b for r,b in zip(row,(1,s,s*s,u,v,u*v)))
    err=d['noise_um']/d['step_um']
    return (even(min(k*l,k*h)-err),even(max(k*l,k*h)+err))
def matches(d,t,z,k):
    a,b=answer(d,t,z)
    return a<=k<=b
def joint(d,t,z,w):
    a,b=answer(d,t,z);x,y=answer(d,t,w)
    return max(a,x)<=min(b,y)
def extrema(z,w):
    # Use v in [max(-1,u-w),min(1,u+w)] after reflection. On each of
    # two edges for fixed u it suffices to examine quadratic extrema.
    a,b,h=z
    vals=[]
    for sign in (-1,1):
        points=sorted({R(-1),R(1),sign*(1-w)})
        for l,r in zip(points,points[1:]):
            if l>=r:continue
            mid=(l+r)/2
            m,n=(0,sign) if abs(mid+sign*w)>1 else (1,sign*w)
            A=h*m;B=a+b*m+n*h;C=b*n
            X=[l,r]
            if A and l<=-B/(2*A)<=r:X.append(-B/(2*A))
            vals.extend(A*x*x+B*x+C for x in X)
    return min(vals),max(vals)
def check_upper(d,T,c):
    w=R(d['prior']['width']);e=d['prior']['sign']
    a,b,h,q,t,g=[R(0)]*6;err=R(0)
    for p,W in zip(c['points'],c['weights'],strict=True):
        f,L,H=T[p]
        m=(L+H)/2; v=m*W
        assert W>0 and L>0
        a+=v*f[0];b+=v*f[1];h+=v*f[2];q+=v*f[3];t+=v*f[4];g+=v*f[5]
        l,r=extrema((f[3],e*f[4],e*f[5]),w)
        # Bound using the actual low and high attenuation, including the half bin.
        err+=W*(half+d['noise_um']/d['step_um']+
                 (H-L)*max(abs(f[0]+l),abs(sum(f[:3])+r))/2)
    assert err==c['error'] and c['ideal']==(a,b,h,q,t,g)
    assert b>=0 and b+2*h>=0 and b+h>0
    l,r=extrema((q,e*t,e*g),w)
    Y=lambda s: a+b*s+h*s*s
    A=Y(half-d['gamma'])+r+err;B=Y(half+d['gamma'])+l-err
    assert c['contract']==d['contract']
    if c['contract']=='hard':
        assert (A,B)==c['gates'] and B-A==c['margin']>0
    else:
        L=Y(half)+l-err;U=Y(half)+r+err
        assert (L,U)==c['gates'] and min(L-A,B-U)==c['margin']>0
    if 'basis'in c:
        rows=[T[p][0] for p in c['points']]
        P,Q=c['basis']
        assert P==(Q if e==1 else Q[::-1])
        for j,(x,y) in enumerate((P,Q)):
            assert sorted((x,y))==[0,1]
            assert rows[x][3+j]>=abs(rows[x][5]) and rows[y][3+j]<=-abs(rows[y][5])
def frontier(d,p,q,M):
    # Independent check with a closed half-bin branch bound. Bound both
    # sources at s endpoints, optimizing explicitly over the strip.
    (a,b,c,u,v,o),l,h=M[p]
    g,j,k=M[q];e=d['noise_um']/d['step_um']
    assert not o and u+v>0 and u*v==0 and g[3]+abs(g[5])<0 and g[4]+abs(g[5])<0
    assert d['prior']['sign']==1 and d['contract']=='hard'
    w=d['prior']['width']
    def bound(r,low):
        s=half-d['gamma'] if low else half+d['gamma']
        level=r-half-e if low else r+half+e
        opt=min if low else max
        t=(opt(level/l,level/h)-a-b*s-c*s*s)/(u+v)
        if low and t>1 or not low and t< -1:return None
        t=max(-1,min(1,t))
        z=max(-1,t-w) if low else min(1,t+w)
        x=(s,t,z) if u else (s,z,t)
        assert ok(d,x)
        return answer(d,M[q],x)[int(low)]
    A=even(min(t*(a-u-v) for t in (l,h))-e)
    B=even(max(t*(a+b+c+u+v) for t in (l,h))+e)
    tab={}
    for r in range(A,B+1):
        low=bound(r,True);hi=bound(r,False)
        if low!=None and hi!=None and low>=hi:return None
        tab[str(r)]=(low,hi)
    return tab
def main():
    D=read('Inputs34');assert D['base']==read('Sheet34')
    V=read('Tests34');assert V['base']['S']==read('Choice34')
    records={};total=0
    for name,obj in V.items():
        d=D[name];T=menu(d);proof=obj['proof'];first=set()
        assert len(T)==obj['S']['legal']
        for a in proof['single']:
            x,y=a['p'];assert opposite(d,x,y)
            for p in a['sites']:
                assert joint(d,T[p],x,y)
                first.add(p)
        assert first==set(T)
        total+=len(first)
        if obj['S']['selected']:
            check_upper(d,T,obj['S']['selected'])
            assert obj['status']=='two'
        elif proof['universal']:
            u=proof['universal'];x,y=u['pair'];assert opposite(d,x,y)
            assert set(dict(u['transcript']))==set(T)
            for p,k in u['transcript']:
                for z in (x,y):assert matches(d,T[p],z,k)
            assert obj['status']=='impossible'
        else:assert obj['status']=='open'
        records[name]=obj['status']
    d=D['wide'];T=menu(d);j=read('Paths34');P=j['points'];lib=j['library'];n=len(P)
    assert set(T.values())=={T[p] for p in P}
    assert set(i for i,k,S in j['branches'])==set(range(n))
    for i,k,S in j['branches']:
        assert {q for q,t,x,y in S}==set(range(n))
        for q,t,x,y in S:
            a=(half-d['gamma'],*lib[x]);b=(half+d['gamma'],*lib[y])
            assert opposite(d,a,b)
            for z in (a,b):
                assert matches(d,T[P[i]],z,k) and matches(d,T[P[q]],z,t)
    triples=read('Extra34')['triple']['successes'];assert triples
    for c in triples:check_upper(d,T,c)
    records['wide-post']='three'
    for name,t in read('Extra34')['frontier'].items():
        d=D[name];M=menu(d)
        assert len(set(t['sites']))==t['additional_type_success']
        for p,q in t['sites']:
            assert frontier(d,p,q,M)
        for (p,q),tab in t['example']:assert frontier(d,p,q,M)==tab
    print('PASS extra frontier inequalities')
    print('PASS individual lower sites',total,'and two-question paths',n*n,'triple proofs',len(triples))
    print(records)
if __name__=='__main__':main()
