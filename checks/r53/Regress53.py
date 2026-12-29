"""Regression math only. No inverse or case identifier used in the cover engine."""
from Rate53 import *
import Cover52,Audit52
from math import comb
from copy import deepcopy
def coefficient(h,lo,hi,i,n):
    # interpolate via finite differences on [lo,hi] then convert monomials
    return sum(h[k]*sum(F(comb(k,m)*comb(i,m),comb(n,m))*lo**(k-m)*(hi-lo)**m for m in range(min(i,k)+1)) for k in range(n+1))
def positive(h):
    D=[];a,b=F(0),F(7,8)
    def go(x,y,k):
        v=min(coefficient(h,x,y,i,len(h)-1) for i in range(len(h)))
        if v>0:D.append([x,y,v])
        else:
            assert k<16
            m=(x+y)/2;go(x,m,k+1);go(m,y,k+1)
    go(a,b,0)
    return D
def dist():
    result={}
    for a,lb in [(F(1,2),F('0.105512')),(F(103,200),F('0.1055348'))]:
        b=1-a;u=F(7,64);r=lb**2
        # polynomial in |w| at e=0
        g=[1,a/16,0,-a/4];z=[F(0)]*7
        for i,v in enumerate(g):
            for j,t in enumerate(g):z[i+j]+=v*t
        z[0]+=b*b/4;z[2]+=a*a-b*b
        p=[-x*r for x in z];p[0]+=u*u
        # d gap / de positive using 0<= |w| <= 7/8, e<=33/64
        assert 2*u*b > r*(b*b+a*F(7,8)*(1+a*F(7,8)*(F(1,4)+2*F(33,64))/4))
        result[str(a)]=dict(lower=lb,bernstein=positive(p))
    # Independently evaluate actual stored edge curves
    g=load("Network");pts=[]
    for name,t in zip(['north','south'],[F(434457,10**6),F(468080,10**6)]):
        E=g['edges']['inner'+name+'0']['space'];assert E['deg']==8
        A=[tuple(map(F,p)) for p in E['H']]
        while len(A)>1:A=[tuple(x+(y-x)*t for x,y in zip(a,b)) for a,b in zip(A,A[1:])]
        v=tuple(z/A[0][-1] for z in A[0][:3])
        x=(1-t*t)/(2+2*t*t);y=t/(1+t*t)
        assert x*x+y*y==F(1,4) and v[1]==y and v[2]==v[0]**2/4-x and abs(v[0]-y*y/2)==F(7,128)
        pts.append(v)
    d=sum((x-y)**2 for x,y in zip(*pts));assert d<F('0.105537573')**2
    result['upper']=dict(points=pts,d2=d)
    return result
def transfer(K,D,r):
    # Re-evaluate a single supplied radius tree with direct integer blossoms
    # on the old chart. Used ONLY for R52 contract comparisons.
    den=1
    import math
    den=math.lcm(*(x.denominator for h in D+K for x in h))
    W=[tuple(int(x*den) for x in l) for l in D]
    diff=[tuple(int((x-y)*den) for x,y in zip(l,m)) for l,m in zip(D,K)]
    L=E=F(0);it=iter(r)
    def f(s):
        nonlocal E,L
        a=next(it);i,j,z=Audit52.cell(s)
        if a=='.':
            for h in '0123':f(s+h)
            return
        if a=='x':return
        assert a in 'p!'
        P=Audit52.local(W,s);R=Audit52.local(diff,s)
        minimum=min(t[-1] for t in P);assert minimum>0
        def size(t):return 2*max(map(abs,t[:3]))+3*abs(t[3])
        v=F(max(map(size,R)),minimum);ell=0
        for st,d in [(1,5),(6,7)]:
            ids=[k for k in range(48-st) if st==6 or k%6!=5]
            m=max(size([x-y for x,y in zip(R[k],R[k+st])]) for k in ids)
            u=max(abs(P[k][3]-P[k+st][3]) for k in ids)
            ell+=((m+v*u)*d*z+16*max(abs(x[3]) for x in R))/minimum
        E=max(E,v);L=max(L,ell)
    f('');assert next(it,None)==None
    return E,L
def regress():
    d=dist();Q0=load('Network')
    def read0(mode,n):return decode(mode,n,{},encode(mode,n,{}))
    z=next(r for r in load('Delta') if r['mode']=='half' and r['n']==24)
    U=read0('half',24)
    R=[]
    for k,h in enumerate(('north','south')):
        old=[tuple(map(F,r)) for r in Q0['faces'][h]['H']]
        tree=z['scope'][k]['tree']
        # Handle proven-off-active squares for the tight result.
        def lookup(path):
            i,j,n=Audit52.cell(path)
            def uv(a,b):
                x=F(a,n);y=F(b,n)
                return ((3*x-1)/(1+x),2*y-1) if k==0 else (2*x-1,(3*y-2)/(2-y))
            x,y=uv(i,j);w,t=uv(i+1,j+1)
            return max(x,-w,y,-t)>F(7,8)
        it=iter(tree)
        def take(s):
            c=next(it)
            if c=='.':return c+''.join(take(s+a) for a in '0123')
            if c=='x':assert lookup(s)
            return c
        assert take('')==tree
        r=transfer(old,U[k],tree)
        assert r==(F(z['scope'][k]['E']),F(z['scope'][k]['L']))
        t='p'
        for j in range(3):t='.'+t*4
        R.append([r,transfer(old,U[k],t)])
    for tag,A in zip(['restricted','depth3'],zip(*R)):
        E,L=map(max,zip(*A));K=L+F(240,7)*E
        assert K<F(1,2)
        d[tag]=dict(E=E,K=K,gap=F('105.5348')-2000*E)
        print(tag,float(E*1000),float(K),float(d[tag]['gap']))
    assert d['restricted']['E']<F('0.003995786') and 2000*d['depth3']['E']<F('105.512')-F('91.50')
    J=read0('half',16)
    assert encode('half',16,{})==(ev/'Wire52-09.bin').read_bytes()
    for k,name in enumerate(('north','south')):Q0['faces'][name]['H']=J[k]
    t=Cover52.solve(Q0,F(9,100),8,25,True)
    assert not t['unresolved'] and t['certified2']>F(9,100)**2
    Audit52.load=lambda k:[t]
    Audit52.cover(J)
    print(t['visits'],t['leaves'],float(t['certified2'])**.5)
    d['fresh']=t
    return d
if __name__=='__main__':regress()
