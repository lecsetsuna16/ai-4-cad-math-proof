"""Synthetic public actions, from geometry and interval endpoints, not prior answer tables."""
from fractions import Fraction as Q
from itertools import product
from functools import lru_cache
from Geometry37 import Action,Model
import json,hashlib
if not __debug__:raise RuntimeError('enable assertions')
def bitids(s):
    while s:
        v=s&-s;yield v.bit_length()-1;s-=v
def select_actions(names,prices,full,outcome,code):
    tab=[code(w) for w in full]
    A=[]
    for j,(name,c) in enumerate(zip(names,prices,strict=True)):
        p,k=(-1,0)
        if name[0] in 'XY':p,k='XY'.index(name[0]),int(name[1])
        A.append(Action(name,c,tuple(x[j]for x in tab),p,k))
    return Model(A,full,tuple(int(outcome(w))for w in full))
def basic(variant=False):
    names=[f+str(i+1)for f in 'JHM' for i in range(4)]
    price=[2,1,2,1,2,3,1,2,3,2,3,3] if variant else [1]*6+[3]*2+[2]*4
    def code(w):
        h,t=w
        return [int(i==h)for i in range(4)]+list(t)+[4+2*t[i] if h==i else 'U' for i in range(4)]
    return select_actions(names,price,list(product(range(4),product(range(2),repeat=4))),lambda w:w[1][w[0]],code)
def cap(bounds):
    L=max(v[0]for v in bounds);R=min(v[1]for v in bounds)
    op=any(l==L and a for l,r,a,b in bounds)
    oq=any(r==R and b for l,r,a,b in bounds)
    if L<R or L==R and not(op or oq):return L,R,op,oq
def inside(J):return (J[0]+J[1])/2
def feasible(a,e,D,same,vec):
    # Intersect preimages as functions of the common calibration. The even
    # platform value was subtracted, hence parity belongs to the residual.
    def pre(k):return (k-Q(1,2)-e,k+Q(1,2)+e,k%2,k%2)
    hold=[pre(k) for k in vec]
    G=[(0,1)] if same else [(0,),(1,)]
    cells=[(-D,D,0,0),hold[2]];tmp=[]
    for ids in G:
        J=cap([hold[i]for i in ids])
        if not J:return
        l,h,u,v=J;tmp.append(J);cells.append((l-a,h+a,u,v))
    T=cap(cells)
    if not T:return
    bias=inside(T)
    ds=[inside(cap([(l-bias,h-bias,o,p),(-a,a,0,0)]))for l,h,o,p in tmp]
    if same:ds*=2
    errors=[max(-e,min(e,c-bias-w))for w,c in zip(ds+[0],vec)]
    assert all(round(bias+w+f)==c for w,f,c in zip(ds+[0],errors,vec))
    return bias,ds,errors
@lru_cache(None)
def residual(a,e,D,same):
    assert 0<=a<=Q(2,5) and 0<=e<=Q(1,2) and 0<=D<=1
    return tuple(z for z in product(range(-2,3),repeat=3)if feasible(a,e,D,same,z))
def shell(rows=None,drift=None,variant=0,raw=False):
    # A reduced menu uses one of each equally priced complementary J pair.
    cross=int(variant==2)
    if rows is None:
        rows=[]
        for i,j,x,y in product(range(2),range(2),range(4),range(4)):
            V=((-1,-1,-1),(1,1,1)) if drift is None else residual(*drift,i==(j^cross))
            rows.extend((i,j,x,y,u,v,h)for u,v,h in V)
    names='J1 J3 M1 M2 M3 M4 R X1 X2 Y1 Y2 F'.split()
    costs={0:[1,1,2,2,2,2,1,1,2,3,5,12],2:[1,1,2,2,2,2,2,2,3,1,4,12],
           3:[1,1,1,3,3,1,4,1,2,1,3,12]}[variant]
    if raw:names+=['J2','J4','C3','C4'];costs+=[1]*4
    def label(w):
        i,j,x,y=w[:4];return (x,y)[i]>=2 or (x,y)[j^cross]==3
    def code(w):
        i,j,x,y,u,v,h=w;t=[x,y]
        M=['U']*4;M[i]=2+2*t[i]+u;M[j+2]=2*t[j^cross]+v
        return [1-i,1-j,*M,h,x//2,x,y//2,y,32*i+16*j+4*x+y]+([i,j,0,0]if raw else [])
    return select_actions(names,costs,rows,label,code)
def majority(n):
    assert n>=4
    return select_actions(['q'+str(i+1)for i in range(n)],[1]*n,list(product([0,1],repeat=n)),
      lambda w:int(sum(w[:4])+w[0]>=3)^(sum(w[4:])%2),lambda w:w)
def holes(n,reverse=False):
    # Row 0 keeps every peak. In other rows, move a low weight to a retained
    # position (or to every retained position) and excise the high peaks.
    return select_actions(['site'+str(j)for j in range(1,n+1)],[1]*n,list(range(n+1)),
       lambda i:i==0,lambda i:tuple(int(i==0 or ((i!=j)^reverse))for j in range(1,n+1)))
def make(name,raw=False):
    if name in ('base','V1'):return basic(name=='V1')
    if name in ('bands','V2'):return shell(variant=2 if name=='V2' else 0,raw=raw)
    if name.startswith('maj'):return majority(int(name[3:]))
    if name in ('V4','V5'):return holes(6 if name=='V4'else 9)
    if name in ('pure','V3'):return shell(drift=(0,0,Q(1)),variant=3 if name=='V3'else 0,raw=raw)
    return shell(drift=(Q(1,25),Q(1,20),dict(low=Q('.41'),mid=Q('.45'),high=Q(1))[name]),raw=raw)
CASES='base bands low mid high pure maj4 maj5 maj6 maj7 V1 V2 V3 V4 V5'.split()
def digest(m):
    return hashlib.sha256(json.dumps([(a.name,a.cost,a.responses)for a in m.actions]+[m.labels]).encode()).hexdigest()
def save(file,r):
    with open(file,'w',encoding='utf8',newline='\n') as out:json.dump(r,out,default=str,indent=1,sort_keys=True)
def grid(m):
    # closure bitmasks for whole fields, nonnegative atomic prices.
    pred=[];p=[]
    for j,a in enumerate(m.actions):
        x=1<<j;c=a.cost
        if a.depth==2:
            h=m.names.index(a.name[0]+'1')
            assert all(i==t//2 for i,t in zip(m.actions[h].responses,a.responses))
            x|=1<<h;c-=m.actions[h].cost
        pred.append(x);p.append(c)
    assert min(p)>0
    return tuple(pred),tuple(p)
def scalar_cost(p,T):return sum(p[i] for i in bitids(T))
def expand(m):
    # Access to the same answer as a raw action need not cost the same.
    P,p=grid(m);D=[]
    for i,a in enumerate(m.actions):
        D.append({v:m.all^mask for v,mask in m.parts[i].items()})
    return P,p,D
