"""Generate exact standalone data. No external executable or CAD system is needed."""
import sys,json,csv
from copy import deepcopy
from pathlib import Path
from time import perf_counter
from collections import Counter
from Shell51 import Q,V,wire,make,narrow,defaultfields
from Edge51 import jet,intervals,Cpoly,restriction,extrema,scale,sub,val
from Check51 import run,topology,links,Stop
from Tasks51 import legacy,scenarios,principal,fields
from Vertex51 import check
from Policy51 import review,twisted
from Error51 import series
HOME=Path(__file__).resolve().parent

def save(d,name,value):
    (d/(name+'51.json')).write_bytes(wire(value)+b'\n')
def modes(g):
    # Anonymous slots first. The search scans physical uses to find active incidences.
    modes={}
    for i in range(6):
        h=defaultfields()
        f='S' if i%2==0 else 'N'
        h[f]=tuple(Q(int(j==i//2)) for j in range(3))
        z=make(h);D={}
        for name,s in g['faces'].items():
            H=s['H'];L=z['faces'][name]['H']
            assert all(x[0:2]+x[3:]==y[0:2]+y[3:] for x,y in zip(H,L))
            delta=[[k,y[2]-x[2]] for k,(x,y) in enumerate(zip(H,L)) if y[2]!=x[2]]
            if delta:D[name]=delta
        modes[str(i)]=D
    h=defaultfields();h['edge']=Q(1)
    t=make(h);edge={}
    for name,r in g['edges'].items():
        Z=t['edges'][name]['space']['H'];L=r['space']['H']
        a=[[k,y[2]-x[2]] for k,(x,y) in enumerate(zip(L,Z)) if y[2]!=x[2]]
        if a:edge[name]=a
    return dict(delta_wZ=modes,edge_delta_wZ=edge)
def apply(g,M,h):
    z=deepcopy(g)
    for i,b in M['delta_wZ'].items():
        coeff=h['NS'[1-int(i)%2]][int(i)//2]
        for k,A in b.items():
            H=z['faces'][k]['H']
            for j,v in A:H[j]=H[j][:2]+(H[j][2]+v*coeff,H[j][-1])
    for k,A in M['edge_delta_wZ'].items():
        H=z['edges'][k]['space']['H']
        for j,v in A:H[j]=H[j][:2]+(H[j][2]+v*h['edge'],H[j][-1])
    return z

def active(g,M):
    U=topology(g)[0];out=[]
    for slot,D in M['delta_wZ'].items():
        for k,us in U.items():
            for name,u in us:
                if name not in D:continue
                F=g['faces'][name];H=F['H'][:];pc=u['pc']
                for j,v in D[name]:H[j]=H[j][:2]+(H[j][2]+v,H[j][-1])
                T=dict(F,H=H)
                cuts=sorted(intervals(F,pc));changed=[]
                for a,b in zip(cuts,cuts[1:]):
                    m=(a+b)/2;p=Cpoly(pc,m);r=jet(F,p,m);s=jet(T,p,m)
                    level=0 if s[0]!=r[0] else 1 if s[1:3]!=r[1:3] else 2 if s[4]!=r[4] else None
                    if level is not None:changed.append([a,b,level])
                if changed:out.append([slot,k,name,changed])
    return out

def defects(g):
    out={}
    for typ in ['reverse','missing','alias','singular','orientation']:
        h=deepcopy(g)
        if typ=='reverse':h['faces']['NE']['loops'][0][0]['sign']=-1
        if typ=='missing':h['faces']['floor']['loops'].pop()
        if typ=='alias':h['faces']['bore']['loops'][0][5]['pc']=h['faces']['bore']['loops'][0][0]['pc']
        if typ=='singular':
            # Same vertical ruling as a set, parameter v=t^2 has zero speed at the start.
            pc=h['faces']['bore']['loops'][0][0]['pc']
            pc['deg']=2;pc['H'].insert(1,pc['H'][0])
        if typ=='orientation':h['faces']['SW']['sense']=-1
        try:
            if typ=='orientation':run(h)
            else:topology(h)
        except Stop as e:out[typ]=e.args[0]
        else:raise ValueError('mutation accepted')
    pinch=[['u','v'],['v','w'],['w','u'],['x','y'],['y','z'],['z','x']]
    try:links({'pinch':pinch})
    except Stop as s:out['pinch']=dict(pairs=pinch,diagnostic=s.args[0])
    return out

def main(d):
    t=perf_counter()
    d.mkdir(exist_ok=True)
    assert not list(d.iterdir())
    g=make();save(d,'Network',g)
    base=run(g)
    assert base['global_check']['solid']
    print('nominal',base['global_check'],Counter(v['result']['grade'] for v in base['edges'].values()),flush=True)
    save(d,'Proof',base)
    M=modes(g);detection=active(g,M)
    assert len(detection)==6 and len({a[1] for a in detection})==1
    M['active']=detection
    save(d,'Layers',M)
    print('response strata',[(a,b,c,h[0][2]) for a,b,c,h in detection],flush=True)
    bad=defects(g)
    h=make(pierce=True);r=run(h)
    assert r['glued'] and not r['global_check']['solid']
    assert all(v['result']['grade']==base['edges'][k]['result']['grade'] for k,v in r['edges'].items())
    save(d,'Defects',dict(structural=bad,intersection=dict(floor=h['faces']['floor'],report=r)))
    save(d,'Vertex',check())
    rows=[];mut=[];gates={}
    for i,a in enumerate([Q(1,10000),Q(1,25),Q(1,2)]):
        f=defaultfields();f['N']=tuple(a if j==i else Q(0) for j in range(3))
        z=apply(g,M,f)
        assert z==make(f)
        r=run(z);t0=r['edges'][detection[0][1]]
        assert all(v['result']['grade']==base['edges'][k]['result']['grade'] for k,v in r['edges'].items() if k!=detection[0][1])
        assert t0['result']['grade']==['gap','G0','G1'][i] and r['glued']==bool(i)
        caps=review(z,'1/5','1/100','3/32')
        gate=caps['decisions']['rad3']
        assert gate['position']=='pass'
        assert (gate['angle'],gate['curvature'])==[('unknown','unknown'),('fail','unknown'),('pass','fail')][i]
        gates[str(i)]=gate
        mut.append(dict(fields=f,proof=t0,global_check=r['global_check'],glued=r['glued']))
        print('defect',i,list(map(float,t0['result']['bracket'])),flush=True)
    save(d,'Mutations',mut)
    save(d,'Tolerance',dict(test=gates,twisted=twisted()))
    for k in [1,2,3]:
        for den in [100,200]:
            h=narrow(k,Q(1,den))
            r=restriction(*h['faces'].values(),*[u['pc'] for u in h['uses']],h['space'])
            e=extrema(r);assert e['grade']==['G0','G1','G2'][k-1]
            rows.append(dict(k=k,h=Q(1,den),source=h,proof=r,extrema=e))
    save(d,'Bands',rows)
    save(d,'Legacy',legacy(HOME))
    save(d,'Rounding',series(narrow(3)['faces']['B']))
    T=scenarios()
    # Every simulated receipt must come from a single stitched source.
    for j,h in enumerate(T['replays']):
        z=apply(g,M,h['sources'])
        assert z==make(h['sources'])
        q=run(z);assert q['global_check']['solid'] and q['glued']
        h['edge']=detection[0][1]
        h['request_reply_bits']=3*len(h['trace'])
        h['trace_bytes']=len(wire(h['trace']))
        h['certificate_bytes']=len(wire(h['direct']))
    save(d,'Costs',T)
    print('prefix tree',T['halfopen']['depth'],T['closed_overlap']['depth'])
    print('wall seconds',round(perf_counter()-t,3))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable exact checks')
    main(Path(sys.argv[1]))
