"""Rational identities and degree certificate. Reads only the supplied oriented B-Rep."""
from fractions import Fraction as F
from itertools import product
from math import comb
from collections import defaultdict
def V(x):return tuple(map(F,x))
def join(P,t):
    n=len(P)-1
    return tuple(sum(comb(n,i)*(1-t)**(n-i)*t**i*x for i,x in enumerate(row)) for row in zip(*P))
def proj(P):
    assert P[-1]>0
    return tuple(x/P[-1] for x in P[:-1])
def curve(p,t):return proj(join([V(x) for x in p['H']],t))
def evalnet(f,u,v):
    K=V(f['breaks'][0]);p,q=f['deg']
    j=min(len(K)-2,sum(s<=u for s in K)-1)
    assert K[j]<=u<=K[j+1] and 0<=v<=1
    H=f['H'];n=len(H)//(q+1)
    return proj(join([join([V(H[((j*p+i)%n)*(q+1)+k]) for k in range(q+1)],v)
                   for i in range(p+1)],(u-K[j])/(K[j+1]-K[j])))
def topology(g):
    E=g['edges'];Z=g['vertices'];F0=g['faces'];assert g['unit']=='mm'
    uses=defaultdict(list);cycles=defaultdict(dict);conn=defaultdict(set)
    assert len(set(map(V,Z.values())))==len(Z)
    for k,b in E.items():
        s=b['space'];n=s['deg'];ks=V(s['breaks'])
        assert n>=1 and ks[0]==0 and ks[-1]==1 and all(t<u for t,u in zip(ks,ks[1:]))
        assert len(s['H'])==1+n*(len(ks)-1) and all(F(h[3])>0 for h in s['H'])
        i,j=b['ends'];assert i!=j and V(Z[i])==proj(V(s['H'][0])) and V(Z[j])==proj(V(s['H'][-1]))
    for a,f in F0.items():
        p,q=f['deg'];K,L=map(V,f['breaks'])
        assert K[0]==0 and K[-1]==1 and L==(0,1) and all(t<u for t,u in zip(K,K[1:]))
        assert p>=1 and q>=1 and len(f['H'])==((len(K)-1)*p+1-f['periodic_u'])*(q+1)
        assert f['sense'] in (1,-1) and all(F(w[3])>0 for w in f['H'])
        for loop in f['loops']:
            assert len(loop)>1
            for l,r in zip(loop[-1:]+loop[:-1],loop):
                p=r['pc'];s=r['sign']
                assert s in (1,-1) and V(p['breaks'])==(0,1) and len(p['H'])==p['deg']+1
                assert all(F(w[2])>0 for w in p['H'])
                i,j=l['edge'],r['edge'];v=E[i]['ends'][int(l['sign']==1)]
                assert v==E[j]['ends'][int(s<0)]
                assert curve(l['pc'],F(l['sign']==1))==curve(p,F(s<0))
                assert i not in cycles[v];cycles[v][i]=j
                uses[j].append((a,s))
    assert set(uses)==set(E) and set(cycles)==set(Z)
    for k,L in uses.items():
        (a,i),(b,j)=L;assert i==-j
        conn[a].add(b);conn[b].add(a)
    stack=[next(iter(F0))];seen=set()
    while stack:
        a=stack.pop()
        if a not in seen:seen.add(a);stack+=list(conn[a])
    assert seen==set(F0)
    for v,D in cycles.items():
        old=a=next(iter(D))
        while a in D:a=D.pop(a)
        assert a==old and not D
    return dict(v=len(Z),e=len(E),f=len(F0),uses=sum(map(len,uses.values())),
             chi=len(Z)-len(E)+sum(2-len(f['loops']) for f in F0.values()))
def add(x,y,sg=1):
    return [a+sg*b for a,b in zip(x,y)]
def mul(x,y):
    a=len(x)-1;b=len(y)-1
    return [sum(x[i]*y[k-i]*F(comb(a,i)*comb(b,k-i),comb(a+b,k))
      for i in range(max(0,k-b),min(a,k)+1)) for k in range(a+b+1)]
def der(h):return [(y-x)*(len(h)-1) for x,y in zip(h,h[1:])]
def det(x,y):return add(mul(x[0],y[1]),mul(x[1],y[0]),-1)
def bisect(h):
    a=[];b=[]
    while h:
        a.append(h[0]);b.append(h[-1])
        h=[(l+r)/2 for l,r in zip(h,h[1:])]
    return a,b[::-1]
def pos(h,k=12):
    if min(h)>0:return min(h)
    assert k>0 and min(h[0],h[-1])>0
    return min(pos(w,k-1) for w in bisect(h))
def circlecover(group):
    # Common radial center derived from four collinear cardinal rays.
    ends=[[curve(p,F(0)) for p in r] for r in group]
    x,y=ends[0][1][0],ends[0][0][1];wmin=[]
    for j in range(4):
        off=[];D=[];W=[]
        for k in [0,1]:
            H=list(zip(*(V(a) for a in group[k][j]['H'])))
            assert all(0<=u<=w and 0<=v<=w for u,v,w in zip(*H))
            A=[add(v,[t*q for q in H[2]],-1) for v,t in zip(H,[x,y])]
            for _ in range(j):A=[A[1],[-a for a in A[0]]]
            assert min(A[0]+A[1])>=0 and A[0][-1]==A[1][0]==0 and A[0][0]>0 and A[1][-1]>0
            L=[add(mul(der(v),H[2]),mul(v,der(H[2])),-1) for v in A]
            off.append(A);D.append(L);W.append(H[2])
        delta=[add(mul(v,W[0]),mul(u,W[1]),-1) for u,v in zip(*off)]
        assert delta[0][0]>0
        for m in [0,1]:
            wmin.append(pos(det(delta,D[m]))) # -det(q_s,q_r)
            for k in [0,1]:wmin.append(pos(det(off[k],D[m]))) # angular rate for every intermediate curve
    return dict(center=[x,y],cross_positive=min(wmin))
def dock(g,H=None):
    from copy import deepcopy
    if H is not None:
        g=deepcopy(g)
        for k,P in zip(['north','south'],H):
            assert 'H' not in g['faces'][k]
            g['faces'][k]['H']=P
    result=topology(g);G=g['faces'];E=g['edges']
    assert set(G)=={'north','south','inner','outer'} and len(E)==18
    for k,f in G.items():
        cap=k in ('north','south')
        assert f['sense']==(1 if k in ('north','outer') else -1)
        assert f['periodic_u']==(not cap)
        assert V(f['breaks'][0])==((0,1) if cap else V([0,'1/4','1/2','3/4',1]))
        assert list(map(len,f['loops']))==([4,4] if cap else [10])
        group=[]
        for li,L in enumerate(f['loops']):
            cols={}
            for e in L:
                b=e['edge'];p=e['pc'];s=e['sign'];C=E[b]['space']
                assert V(C['breaks'])==(0,1)
                if cap:
                    j=int(b[-1]);assert j in range(4) and b==['outer','inner'][li]+k+str(j)
                    assert s==f['sense']*(1-2*li)
                    cols[j]=p
                else:
                    assert p['deg']==1
                    if b.endswith('seam'):
                        assert b==k+'seam'
                        ref=lambda t:(F(s==f['sense']),t)
                    else:
                        j=int(b[-1]);assert b==k+('north' if 'north' in b else 'south')+str(j) and j in range(4)
                        ref=lambda t:((j+t)/4,F('north' in b))
                        assert s==f['sense']*(-1 if 'north' in b else 1)
                    assert all(curve(p,t)==ref(t) for t in [F(0),F(1,2),F(1)])
                if cap and H is not None:continue # wall update uses decoded cap trace as definition
                d=p['deg']*sum(f['deg'])+C['deg']
                for i in range(d+1):
                    t=F(i,d);X=curve(p,t)
                    assert evalnet(f,*X)==curve(C,t)
            if cap:group.append([cols[j] for j in range(4)])
        if cap:result[k]=circlecover(group[::-1])
    return result
