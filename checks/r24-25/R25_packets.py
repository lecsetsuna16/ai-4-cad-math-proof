"""R24 transcript compression check. python -B R25_packets.py <R24 directory> [local|174]
Offline packet selection. The verifier receives only the free history and an ordered
list of addresses with replies. R24's valid-source promise is retained.
"""
from pathlib import Path
from fractions import Fraction as F
from math import floor,ceil
import sys,json,gzip
if not __debug__:raise RuntimeError("enable assertions")
base=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(base))
from Locate24 import anchor, start, pathplan, estimate_all, local_result
from Lab24 import scene
scale=10**8

def bounds(P,D):
    # project one measurement strip onto each pilot residual. No archived trees.
    L=[-scale//2]*42; R=[scale//2]*42
    lo=[None]*42; hi=[None]*42
    for q,code in D.items():
        if q in anchor:continue
        z=P.pred(q);a=P.leverage(q)
        width=1+sum(abs(b) for b in a)
        for j,b in enumerate(a):
            if not b: continue
            err=(width-abs(b))/(2*abs(b))
            for r in range(3):
                k=3*j+r; center=(code[r]-z[r])/b
                l=floor((center-err)*scale);u=ceil((center+err)*scale)
                if l>L[k]:L[k]=l;lo[k]=q
                if u<R[k]:R[k]=u;hi[k]=q
    assert all(l<=r for l,r in zip(L,R))
    return list(map(list,zip(L,R))),(set(lo+hi)-{None})

def select(s,c,w,h):
    D={(F(u),F(v)):val for _,_,u,v,val in s['log']}
    p=s['summary']['depth']
    if p==16:
        P,_=start(c,w,h,lambda q:D[q],p)
        boxes,keep=bounds(P,D)
        assert all(r-l<=[2750000,6800000,2750000][i%3]for i,(l,r)in enumerate(boxes))
        qs=list(anchor)+sorted(keep)
    else:
        qs=list(anchor)
        for axis in s['proof']['brackets']:
            for row in axis['lines']:
                t=F(row['at'])
                for x,y,k in row['bands']:
                    for u in (F(x),F(y)):
                        qs.append((u,t) if axis['kind']=='u' else (t,u))
    assert len(qs)<=98 and all(q in D for q in qs)
    return [[str(u),str(v),D[(u,v)]] for u,v in qs]

def receive(c,W,h,packet,p,gamma):
    # No source geometry, output label, selection history, cut thresholds or proof.
    ordered=[(F(u),F(v)) for u,v,z in packet]
    D=dict(zip(ordered,[z for u,v,z in packet]))
    assert list(ordered[:14])==list(anchor)
    assert len(ordered)==len(D) and all(0<t<1 and (2**p)%t.denominator==0 for q in D for t in q)
    P,_=start(c,W,h,lambda q:D[q],p)
    if p==16:
        boxes,_=bounds(P,D)
        assert all(r-l<=[2750000,6800000,2750000][i%3]for i,(l,r)in enumerate(boxes))
        return local_result(P,boxes,gamma,'review')
    assert len(packet)==98
    it=iter(ordered[14:])
    plans=[pathplan(P,i) for i in range(3)]
    for axis in plans:
        i=axis['axis'];j=int(axis['kind']=='v')
        for row in axis['lines']:
            for band in row['bands']:
                q,r=next(it),next(it)
                assert q[1-j]==r[1-j]==row['at']
                assert D[q][i]<=band[2]<D[r][i]
                assert abs(q[j]-r[j])==F(1,2**p)
                assert min(band[:2])<=min(q[j],r[j]) and max(q[j],r[j])<=max(band[:2])
                band[:2]=q[j],r[j]
    return estimate_all(P,plans,gamma,'review')

for mode in sys.argv[2:] or ['local','174']:
    logs=json.load(gzip.open(base/('Trace'+mode+'-24.json.gz'),'rt',encoding='utf8'))
    result=[]
    for i,s in enumerate(logs):
        c,_,w,h,_=scene(i//2)
        p=s['summary']['depth'];g=F(s['summary']['gamma'])
        packet=select(s,c,w,h)
        restored=json.loads(json.dumps(packet))
        verdict=receive(c,w,h,restored,p,g)
        assert verdict['label']==s['result']['label'] and verdict['label'] in ('pass','fail')
        print(mode,c.M,i%2,len(s['log']),len(packet),verdict['label'],[float(F(a))for a in verdict['E_interval']],flush=True)
        result.append({'M':c.M,'p':p,'gamma':str(g),'packet':packet})
    Path(__file__).with_name('R25_packet_'+mode+'.json').write_text(json.dumps(result,indent=1)+'\n',encoding='utf8')
