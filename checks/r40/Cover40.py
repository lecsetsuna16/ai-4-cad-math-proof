"""Exact one-dimensional interval cover and product packing. No application datasets."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
from math import ceil,floor
import csv,json
if not __debug__:raise RuntimeError("assertions required")

def radius(tau,g,L,e,d,bits,grey):
    # If the high side is open (strictly above tau) we may spend equality on distance.
    pairs=[(tau-g,tau+g,False)]if not grey else [(tau-g,tau,True),(tau,tau+g,False)]
    caps=[]
    for low,high,hi_open in pairs:
        if d:
            m=round((low+e)/d)
            assert 0<=m<2**bits-1
            cut=(m+Q(1,2))*d
            closed=hi_open or m%2==1
        else:cut=low+e;closed=hi_open
        caps.append(((high-e-cut)/L,closed))
    return min(caps)
def solve_interval(t0,t1,ranges):
    # targets are real numbers in [t0,t1], each address covers an interval
    # (lo,hi), with a Boolean at each end for equality. Singles included.
    ends=sorted({t0,t1}|{x for l,r,_,_ in ranges for x in (l,r)if t0<x<t1})
    points=sorted(ends+[(l+r)/2 for l,r in zip(ends,ends[1:])])
    taken=[];dual=[];right=None
    for t in points:
        if right and (t<right[0] or t==right[0]and right[1]):continue
        hits=[(r,c,-i) for i,(l,r,b,c)in enumerate(ranges)
              if (l<t or l==t and b) and (t<r or t==r and c)]
        if not hits:return dict(miss=str(t))
        r,c,i=max(hits);taken.append(-i);dual.append(str(t));right=(r,c)
    return dict(probes=taken,packing=dual)
def one(kind,row,b,W,H,tau):
    S=1<<b;name=row[0];rules=row[-1]
    a=list(map(Q,row[1:-1]));bits=1
    if kind=='meter':
        L,g,e,drift,eta,d,bits=a;bits=int(bits)
        assert 0<g<tau and L>0 and min(a[2:])>=0
        R,c=radius(tau,g,L,e+drift,d,bits,rules=='review')
        def dim(w):
            I=[]
            for i in range(S+1):
                v=i*w/S
                I.append((min(w,v+eta)-R,max(Q(0),v-eta)+R,c,c))
            return solve_interval(Q(0),w,I)
        X=dim(W);Y=dim(H)
    else:
        r,guard,eta,g=a;R=r-eta-guard;c=rules=='closed'
        assert (W,H)==(4,2)and g==Q(1,2)and 0<r<=Q(1,4)and min(eta,guard)>=0
        assert not c or eta==guard==0
        I=[];K=[]
        # center c_x <= 1+r is welded to P. X<=1+eta cannot exclude P.
        for i in range(S+1):
            u,v=i*W/S,i*H/S
            if 1+eta<u<Q(7,2)-eta and R>0:
                # Missing the left wall is allowed only for a welded square.
                I.append((u-R,max(1+r,u+R),c,c or u+R<=1+r))
            else:I.append((4,-1,False,False))
            K.append((v-R,v+R,c,c))
        X=solve_interval(Q(5,4)-r,3-r,I)
        Y=solve_interval(r,H-r,K)
    rec=dict(kind=kind,name=name,b=b,radius=str(R),closed=c,X=X,Y=Y)
    ok='miss'not in X and 'miss'not in Y
    N=len(X['probes'])*len(Y['probes']) if ok else None
    wire=3+N*(2*b+1+bits) if ok and bits else None
    rec.update(N=N,wire=wire,synced=3+N*bits if ok and bits else None)
    return rec

def run(path):
    o=json.loads(Path(path).read_text(encoding='utf8'));W,H=map(Q,o['domain_mm']);tau=Q(o['tau_um'])
    rows=[]
    for kind in ('meter','trim'):
        for r in o[kind]:
            R=[one(kind,r,b,W,H,tau)for b in o['grid_depths']]
            rows.extend(R)
            print(kind,r[0],R[0]['radius'],R[0]['closed'],[p['N']for p in R],min(((p['wire'],p['b']) for p in R if p['wire']),default=None))
    Path('Plans40.json').write_text(json.dumps(rows,indent=1),encoding='utf8')
    with open('Costs40.csv','w',newline='',encoding='utf8')as f:
        w=csv.writer(f);w.writerow('kind name depth radius equality nx ny N bits_explicit bits_sync miss_axis miss_mm'.split())
        for p in rows:
            U=next((q for q in ('X','Y')if 'miss'in p[q]),None)
            w.writerow([p[k]for k in ('kind','name','b','radius','closed')]+[len(p[q].get('probes',[]))for q in ('X','Y')]+
                [p['N']if p['N']else 'impossible',p['wire'],p['synced'],U,p[U]['miss']if U else None])
if __name__=='__main__':
    import sys
    run(sys.argv[1]if len(sys.argv)>1 else 'Jobs40.json')
