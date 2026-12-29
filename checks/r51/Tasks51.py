"""Turn exact action traces into complete true nets and adversarial tapes."""
from Cost51 import example,labels,child,root
from Shell51 import curve,net,V,Q,wire,make,defaultfields
from Edge51 import restriction,extrema,positive,sub,mul,sq,scale,val
from pathlib import Path
from fractions import Fraction
import json
def legacy(folder):
    G=json.loads((folder/'input/round50/evidence/Seam50.json').read_bytes())['source']
    def c(H):return dict(breaks=[0,1],deg=len(H)-1,H=H)
    def split(F):
        p=F['degrees'][0];K=V(F['knots'][0]);t=Q(1,2)
        Z=list(map(V,F['points']))
        while K.count(t)<p:
            k=max(i for i,h in enumerate(K) if h<=t);s=K.count(t)
            A=Z[:2*(k-p+1)]
            for i in range(k-p+1,k-s+1):
                a=(t-K[i])/(K[i+p]-K[i])
                for j in (0,1):A.append(tuple((1-a)*h+a*w for h,w in zip(Z[2*i-2+j],Z[2*i+j])))
            Z=A+Z[2*(k-s):]
            K=K[:k+1]+(t,)+K[k+1:]
        return dict(deg=[p,1],breaks=[[0,t,1],[0,1]],H=Z,sense=1,periodic_u=False)
    rows=restriction(split(G['A']),split(G['B']),c(G['pcA']),c(G['pcB']),c(G['edge']))
    return dict(rows=rows,maximum=extrema(rows))
def principal(g):
    a,b=g['faces']['SE'],g['faces']['NE']
    def pc(f):return next(t['pc'] for t in f['loops'][0] if t['edge']=='rad3')
    rows=restriction(a,b,pc(a),pc(b),g['edges']['rad3']['space'])
    return dict(rows=rows,maximum=extrema(rows))
def fields(z,mu=Q(0),edge=0):
    s,n,x,y=z
    d=Q(edge,10000)
    return dict(N=(d,Q(n,25),mu+y/2),S=(d,Q(s,25),mu+x/2),edge=d)
def angle_or_curv(report,k=3):
    top=report['maximum']
    if top['grade']=='G0':
        # tan(normal-angle) > 0.01
        assert top['best']['sq']>Q(1,10000)
        return 2
    elif top['grade']=='G1':
        gate=Q(3,4<<k)
        if top['upper2']<=gate**2:return 1
        assert top['best']['sq']>gate**2
        return 2
    assert top['grade']=='G2';return 1
def adversaries(m,closed):
    h=Q(1,1<<m)
    x,y=(h,2*h) if closed else (5*h/4,9*h/4)
    rows=[(0,0,x,y),(1,0,x,y),(0,1,x,y),(0,0,x-h,y),(0,0,x,y+h)]
    if closed:rows.append((0,0,x-h/2,y+h/2))
    result=[]
    for j,a in enumerate(rows):
        # Legal tapes. At dyadic cuts choose a fixed side for the entire history.
        side=('left','right') if closed else ('right','right')
        if closed and j==4:side=('left','left')
        if closed and j==5:side=('right','left')
        def tape(t,s):
            w=t*(1<<(m+3));q=int(w)
            if s=='left' and w==q and q>0:q-=1
            return format(q,'0%db'%(m+3))
        bits=[str(a[0]),str(a[1]),tape(a[2],side[0]),tape(a[3],side[1])]
        result.append(dict(world=a,convention=side,prefix=bits,label=1 if j==0 else 2))
    return result
def scenarios():
    d=example()
    for r in d['replays']:
        f=fields(r['fields'],Q(1,20),1)
        report=principal(make(f))
        assert angle_or_curv(report)==r['label']
        r['sources']=f;r['direct']=report
    for closed in (False,True):
        A=adversaries(3,closed)
        for r in A:
            f=fields(r['world'])
            t=principal(make(f))
            assert angle_or_curv(t)==r['label']
            r.update(maximum=t['maximum'])
        d['closed_overlap' if closed else 'halfopen']['lower']=A
    return d
if __name__=='__main__':
    t=legacy(Path('.'))
    print([(x['start'],x['end'],x['grade']) for x in t['rows']],t['maximum']['bracket'])
    d=scenarios()
    for r in d['replays']:print(r['trace'],r['label'],r['direct']['maximum'].get('bracket'))
