"""Native B-Rep checker for the declared warped annulus. No root location is taken as input."""
from pathlib import Path
import sys, json
from fractions import Fraction as F
from itertools import product
from collections import defaultdict,Counter
sys.path.insert(0,str(Path(__file__).resolve().parent/'input'))
from Edge51 import Cpoly,sub,mul,add,scale,sq,der,cart,V,positive,bern,O,I,trim,plus,span
from Check51 import links,evalrow
def conj(P,a,b):return tuple(add(scale(x,a),scale(y,b)) for x,y in zip(P[0],P[1]))
def direction(P):
    x,y,w=P
    return sub(mul(x,der(y)),mul(y,der(x)))
def pull(P,k):
    u,v,w=P
    if k=='north':
        D=add(w,u)
        return mul(w,sub(scale(u,3),w)),mul(D,sub(scale(v,2),w)),mul(w,D)
    D=sub(scale(w,2),v)
    return mul(D,sub(scale(u,2),w)),mul(w,sub(scale(v,3),scale(w,2))),mul(w,D)
def image(x,y,z,d):
    # Cleared homogeneous map. The chart is in millimetres.
    X=add(mul(z,d),scale(sq(y),F(1,2)));w=sq(d)
    return mul(X,w),mul(mul(y,d),w),sub(scale(sq(X),F(1,4)),mul(mul(x,d),w)),sq(w)
def equal(A,B):
    return all(mul(a,B[-1])==mul(b,A[-1]) for a,b in zip(A[:-1],B[:-1],strict=True))
def canon(j,r):
    d=V([1,0,1]);u=V([r,0,-r]);v=V([0,2*r])
    for _ in range(j):u,v=scale(v,-1),u
    return u,v,d
def check(g):
    vs=g['vertices'];ed=g['edges'];fs=g['faces']
    assert g['unit']=='mm' and g['orientation']=='outward'
    assert set(fs)=={'north','south','inner','outer'}
    rr={k:F(g['trim'][k]) for k in ('inner','outer')}
    assert rr=={'inner':F(1,2),'outer':F(7,8)}
    uses=defaultdict(list);K=defaultdict(list);adj=defaultdict(set)
    assert len(set(map(V,vs.values())))==len(vs)==16 and len(ed)==18
    for e,d in ed.items():
        c=d['space'];h=c['H'];assert V(c['breaks'])==(0,1) and len(h)==1+c['deg'] and min(F(a[-1]) for a in h)>0
        P=Cpoly(c,F(1,2))
        assert [cart(P,t) for t in (0,1)]==[V(vs[k]) for k in d['ends']]
        assert d['ends'][0]!=d['ends'][1]
    def graph(U,k,a,b):
        return tuple(evalrow(U,a,b))
    for k,f in fs.items():
        face=k not in rr
        assert f['sense']==(1 if k in ('north','outer') else -1)
        assert f['periodic_u']==(not face) and len(f['loops'])==1+face
        assert list(f['deg'])==([7,5] if face else [9,2]) and V(f['breaks'][1])==(0,1)
        assert V(f['breaks'][0])==((0,1) if face else V([0,'1/4','1/2','3/4',1]))
        assert min(F(x[-1]) for x in f['H'])>0
        # Polynomial identity verified below at more than the total cross-degrees per variable.
        for j in range(1 if face else 4):
            for i,t in product(range(14 if face else 18),range(10 if face else 5)):
                u=F(i,13) if face else (j+F(i,17))/4
                v=F(t,9 if face else 4)
                x,y,z=graph(f,k,u,v)
                a,b,c=x*x/4-z,y,x-y*y/2
                if face:
                    if k=='north':assert (a*(1+u),b)==(3*u-1,2*v-1)
                    else:assert (a,b*(2-v))==(2*u-1,3*v-2)
                    assert c==f['sense']*(a*a+b*b-F(9,64))/2
                else:
                    r=rr[k];s=u*4-j;d=1+s*s
                    for _ in range(j):a,b=b,-a
                    assert a*d==r*(1-s*s) and b*d==2*s*r
                    assert c==(v-F(1,2))*(r*r-F(9,64))
        for li,L in enumerate(f['loops']):
            assert len(L)==(4 if face else 10)
            for j,e in enumerate(L):
                name=e['edge'];pc=e['pc'];a=e['sign'];op=L[j-1]
                assert a in (1,-1) and V(pc['breaks'])==(0,1) and pc['deg']==(4 if face else 1) and len(pc['H'])==pc['deg']+1
                assert all(F(h[-1])>0 for h in pc['H'])
                T=Cpoly(pc,F(1,2));last=Cpoly(op['pc'],F(1,2))
                assert cart(T,int(a<0))==cart(last,int(op['sign']>0))
                st=ed[name]['ends'][int(a<0)]
                assert st==ed[op['edge']]['ends'][int(op['sign']>0)]
                uses[name].append((k,a))
                K[st].append((op['edge'],name))
                E=Cpoly(ed[name]['space'],F(1,2))
                if name.endswith('seam'):
                    assert name==k+'seam'
                    u=int(a==f['sense'])
                    assert equal(T,(I if u else O,V([0,1]),I))
                    r=rr[k];w=(r*r-F(9,64))/2
                    assert equal(E,image((r,),O,V([-w,2*w]),I))
                    continue
                ring='inner' if name.startswith('inner') else 'outer'
                sg=1 if 'north' in name else -1
                i=int(name[-1]);r=rr[ring];X,Y,W=canon(i,r)
                assert name==ring+('north' if sg==1 else 'south')+str(i) and 0<=i<4
                if face:
                    assert (ring=='inner')==li and a==f['sense']*(1-2*li) and sg==f['sense']
                    assert all(min(bern(c,0,1))>=0 and min(bern(sub(T[-1],c),0,1))>=0 for c in T[:2])
                    Z=pull(T,k);assert equal(Z,(X,Y,W))
                    assert positive(direction(Z),F(0),F(1))
                else:
                    assert k==ring and a==-sg*f['sense']
                    assert equal(T,(V([F(i,4),F(1,4)]),I if sg==1 else O,I))
                assert equal(E,image(X,Y,scale(W,sg*(r*r-F(9,64))/2),W))
    assert set(uses)==set(ed) and set(K)==set(vs)
    for key,c in uses.items():
        (a,i),(b,j)=c;assert i==-j
        assert (a==b)==key.endswith('seam')
        adj[a].add(b);adj[b].add(a)
    links(K)
    assert all(len(z-{'north','south'})==2 for k,z in adj.items() if k in ('north','south'))
    return dict(links=K,uses=uses,adjacent={k:sorted(v) for k,v in adj.items()},
        chi=len(vs)-len(ed)+2,commonArcs=16,periodic=2,
        pair_types=dict(self=4,adjacent=4,disjoint=2),weight_min={k:min(F(p[3]) for p in f['H']) for k,f in fs.items()})
def cases(g,z):
    def chart(f,x,y):return evalrow(f,F(x),F(y))
    def path(r):
        U,V0=(1+r)/(3-r),F(1,2)
        T,Q=(1+r)/2,F(2,3)
        A=chart(g['faces']['north'],U,V0);B=chart(g['faces']['south'],T,Q)
        return dict(x=r,north=(U,V0),south=(T,Q),difference=A[0]-B[0],
                    distance2=sum((a-b)**2 for a,b in zip(A,B)),xyz=A)
    a,b=map(F,(g['trim']['inner'],g['trim']['outer']))
    result={}
    for k,l in [('full',0),('changed',F(z['only_trim_change']['inner'])),('current',a)]:
        # Scan a legal path without using the radius of the locus.
        H=[path(F(i,64)) for i in range(65) if l<=F(i,64)<=(b if k!='full' else 1)]
        if k=='changed':
            for f in ['north','south']:
                for j,pc in enumerate(z['only_trim_change'][f][1]):
                    assert equal(pull(Cpoly(pc['pc'],F(1,2)),f),canon(int(pc['edge'][-1]),l))
        zeros=[h for h in H if not h['distance2']]
        if k!='current':
            w=zeros[0];j=H.index(w);assert H[j-1]['difference']<0<H[j+1]['difference']
            result[k]=dict(hit=w,bracket=[H[j-1],H[j+1]])
        else:
            assert not zeros
            u=min(H,key=lambda v:v['distance2'])
            assert u['distance2']<F(1,8)**2
            result[k]=dict(too_close=u,requested=F(1,8))
    # Search rational pairs. No instruction to treat the seam as a hole.
    hit={}
    for i in range(1,33):
        v=F(i,32);a=chart(z['B'],F(1,3),v)
        if a[2]==0 and -1<a[1]<0:
            assert a==chart(z['A'],a[0],-a[1])
            hit=dict(A=(a[0],-a[1]),B=(F(1,3),v),same=a)
            break
    assert hit
    T={}
    for i in range(1,48):
        x=F(i,48);u=x/(2-x);v=F(1,2);a=chart(z['self_cross'],u,v)
        if a in T:
            result['self_intersection']=dict(pair=[(T[a],v),(u,v)],xyz=a);break
        T[a]=u
    assert 'self_intersection' in result
    result['return_to_A']=hit
    return result
