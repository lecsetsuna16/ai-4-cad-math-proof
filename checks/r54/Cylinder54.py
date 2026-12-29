"""Synthetic periodic trimmed networks only. Discovery works from arrays, not scenario labels.
Positive piecewise NURBS in homogeneous form. Each band uses four common knot intervals.
"""
from Curve54 import *
from pathlib import Path
import json
def turn(x,y,j):
    for _ in range(j):x,y=-y,x
    return (x,y)
def block(j,s):
    # quadratic homogeneous arc scaled by a positive, nonconstant linear form.
    nx=(Q(1),Q(1),Q(0));ny=(Q(0),Q(1),Q(2));d=(Q(1),Q(1),Q(2))
    a,b=zip(*(turn(x,y,j) for x,y in zip(nx,ny)))
    E=[(*z,0,w) for z,w in zip(zip(a,b),d)]
    L=(Q(1),Q(1,2))
    S=[[(x,y,k*w,w) for k in (0,s)] for x,y,w in zip(*(product1(t,L) for t in (a,b,d)))]
    return E,S
def network(A,B):
    return dict(unit='mm',axis_breaks=[0,1,2,3,4],period=4,
        bands=[dict(sense=s,seam_u=[4,0],low_v=0,high_v=1,outer_ring=[[0,0],[4,0],[4,1],[0,1]],
            surfaces=[block(i,s)[1] for i in range(4)]) for s in [1,-1]],
        edges=[dict(space=block(i,1)[0],uses=[dict(sign=sgn,along=list(X),across=0)
             for sgn,X in zip([1,-1],[A[i],B[i]])]) for i in range(4)])
def samples():
    I=V((0,1));F=(Q(0),Q(3,4),Q(1));G=(Q(0),Q(1,4),Q(1))
    R=V([0,Q(7,5),Q(-2,5),1]);Z=V([0,0,1]);out=V([0,3,1])
    P=[I]*4
    base=network(P,P);a=network([I,R,I,I],P)
    b=network([F]*4,[F]*4);c=network([I,I,G,I],[I,I,F,I]);gap=network(P,P)
    for e in gap['edges']:
        for i,t in enumerate(e['space']):
            e['space'][i]=(t[0],t[1],t[3]/1000,t[3])
    d=network(P,P);d['edges'][-1]['uses'][0]['sign']=-1
    return [base,a,b,c,network([Z]*4,[Z]*4),network([I,I,I,out],P),gap,d]
def evalh(P,t):
    w=point(tuple(zip(*P)),t)
    return tuple(x/w[-1] for x in w[:-1])
def same(A,B,x):
    P=compose(A,x);T=tuple(zip(*B))
    return all(product1(a,T[3])==product1(b,P[3]) for a,b in zip(P[:3],T[:3]))
def search_edge(S,record):
    E=record['space'];sides=record['uses']
    L=[[h[0] for h in H] for H in S]
    if [q['sign'] for q in sides]!=[1,-1] or any(q['across']!=0 for q in sides):return dict(status='incidence')
    if not all(min(t[-1] for t in h)>0 for h in L+[E]):return dict(status='denominator')
    I=V((0,1));v=[V(q['along']) for q in sides]
    for h in L:
        if not same(h,E,I):
            # A coordinate of E is strictly separated from both full faces.
            for k in range(3):
                allS=[r[k]/r[3] for M in S for p in M for r in p]
                gap=min(r[k]/r[3] for r in E)-max(allS)
                if gap>0:return dict(status='fixed-wall-obstruction',lower=gap)
            z=E[0][2]/E[0][3]
            if all(r[2]/r[3]==z for r in E) and any(max(r[2]/r[3] for p in M for r in p)<z for M in S):
                return dict(status='fixed-wall-obstruction',lower=z)
            return dict(status='unsupported')
    if any(x[0]!=0 or x[-1]!=1 for x in v):return dict(status='anchor')
    if all(same(h,E,x) for h,x in zip(L,v)):return dict(status='keep',stored=v)
    if v[0]==v[1] and all(c>=0 for c in derivative(v[0])):
        return dict(status='common-map',alpha=v[0],zero_speed=min(derivative(v[0]))==0)
    # prove order obstruction or out-of-domain before making an identity candidate
    P=tuple(a-b for a,b in zip(evalh(E,1),evalh(E,0)))
    g=Q(0);w=None;outside=None;peak=None;peak2=0
    for j in range(65):
        t=Q(j,64);a,b=[at(x,t) for x in v]
        if min(a,b)<0 or max(a,b)>1:
            outside=t;break
        x,y=[evalh(E,u) for u in (a,b)]
        z=mag(tuple(h-k for h,k in zip(x,y)))/4
        if z>peak2:peak=t;peak2=z
        for i,X in enumerate((x,y)):
            m=sum(r*q for r,q in zip(P,X))
            if w and (w[0]-m)>g:g=w[0]-m;W=(w[1],t,w[2],i)
            if not w or m>w[0]:w=(m,t,i)
    if outside!=None:return dict(status='outside-replace',witness=outside,replacement=[I,I])
    if peak2 or g:
        return dict(status='incompatible-replace',same_time=peak,order_pair=W if g else None,
            common_floor_sq=max(peak2,g*g/(4*mag(P))),replacement=[I,I])
    return dict(status='unknown')
def classify(net):
    return [search_edge([b['surfaces'][i] for b in net['bands']],e) for i,e in enumerate(net['edges'])]
def save(t):return json.dumps(t,default=str,separators=(',',':'),sort_keys=True)
if __name__=='__main__':
    D=[dict(net=s,result=classify(s)) for s in samples()]
    (Path(__file__).resolve().parent/'evidence'/'cylinders.json').write_text(save(D),encoding='ascii')
    for item in D:print([r['status'] for r in item['result']])
