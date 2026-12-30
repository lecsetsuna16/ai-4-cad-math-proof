"""Boundary certificates and active-knot witnesses. UV ownership is exact, not a raster mask."""
from loops import *
from bisect import bisect_right
def pass1(paths,U,V,bits):
    axes=(U,V);internal=(U[1:-1],V[1:-1]);mixed=set()
    tables={(k,t):dict(bounds=set((x,x)for x in axes[1-k]),over=set())for k in range(2)for t in internal[k]}
    trace=[]
    for i,loop in enumerate(paths):
        for j,h in enumerate(loop):
            C=h['C'];e=events(C,axes,bits)
            trace.append(dict(loop=i,part=j,**e))
            for k,t in e['overlap']:
                if (k,t)not in tables:continue
                a,b=sorted([un(C[0])[1-k],un(C[-1])[1-k]])
                tables[k,t]['over'].add((a,b))
                tables[k,t]['bounds'].update([(a,a),(b,b)])
            for p in e['events']:
                for k,t,_ in p['hit']:
                    if (k,t)in tables:tables[k,t]['bounds'].add(p['uv'][1-k])
            for _,(x,y) in e['samples']:
                if x not in U and y not in V:mixed.add((bisect_right(U,x)-1,bisect_right(V,y)-1))
    return tables,trace,mixed
def classify(base,paths):
    U,V=base['U'],base['V'];axes=(U,V)
    for bits in (8,16,32,64):
        tables,trace,mixed=pass1(paths,U,V,bits)
        overlap=False
        for item in tables.values():
            B=sorted(item['bounds'])
            if any(a[1]>=b[0]for a,b in zip(B,B[1:])):
                overlap=True;break
        if not overlap:break
    else:return dict(status='unknown',reason='unseparated_event_boxes',critical=B)
    regions=[]
    for p in base['blocks']:
        i,j=p['index'];a,b,c,d=p['box']
        if (i,j)in mixed:t='mixed'
        else:
            t=inside(paths,((a+b)/2,(c+d)/2))
            req(t!='boundary','unordered_events')
        regions.append(t)
    lines=[]
    for (k,x),v in tables.items():
        B=sorted(v['bounds']);segments=[]
        for (_,a),(b,_) in zip(B,B[1:]):
            t=(a+b)/2
            point=(t,x) if k else (x,t)
            label=inside(paths,point)
            assert (label=='boundary')==any(c<t<d for c,d in v['over'])
            segments.append([a,b,label])
        lines.append(dict(axis=k,at=x,marks=B,overlap=sorted(v['over']),gaps=segments))
    for e in base['jumps']:
        l,h=e['span'];k=e['axis']
        obj=next(row for row in lines if row['at']==e['at'] and row['axis']==k)
        interior=[(a,b)for a,b,t in obj['gaps']if l<=a<b<=h and t=='in']
        e['two_sides']=bool(interior)
        if interior and e['order'] is not None:
            # A nonzero leading polynomial has only finitely many roots.
            a,b=interior[0]
            P=next(v for v in e['lead']if v)
            n=max(j[1-k] for j in P)
            for t in range(1,n+2):
                p=a+(b-a)*t/(n+2)
                val0=sum(w*p**(i if k else j)for i,j,w in P)
                if val0:
                    e['witness']=dict(point=[p,e['at']]if k else [e['at'],p],lead=val0)
                    break
            assert 'witness'in e
    return dict(status='certified',trace=trace,lines=lines,open_cells=regions,bits=bits)
def process(base,inp):
    dom=[[v[0],v[-1]]for v in [base['U'],base['V']]]
    if base['aliases']!='not_assumed':return dict(status='unknown',reason='periodic_lift_required'),None
    if inp.get('loops') is None:
        paths=[]
        topo=dict(status='certified',mode='full_domain')
        if 'loops'in inp:return dict(status='unknown',reason='missing_domain'),None
    else:
        if not inp['loops']:return dict(status='invalid',reason='no_outer'),None
        try:
            paths=parse(inp['loops'])
            topo=certificate(paths,dom,depth=inp.get('topology_depth',16))
        except ValueError as e:return dict(status='invalid_input',reason=str(e)),None
        if topo['status']!='certified':return topo,None
    try:parts=classify(base,paths)
    except ValueError as e:parts=dict(status='unknown',reason=str(e))
    return dict(status=parts['status'],domain=dom,topology=topo,parts=parts),paths
def approx(base,A,paths,inp):
    if A.get('topology',{}).get('status')!='certified' or not paths:return dict(status='unknown',reason='no_verified_loops')
    L=base['status']['L']
    if L is None:return dict(status='unknown',reason='no_global_L')
    tau=F(inp['tau_um'])
    if tau<=0:return dict(status='unknown',reason='no_positive_budget')
    t=certificate(paths,A['domain'],tau/(1000*L) if L else None,inp.get('approx_depth',16))
    if t['status']!='certified':return t
    return dict(status='pass',mode='lifted_polyline',tau_um=tau,position_um=t['uv_Linf']*L*1000,
                lost_and_extra_uv_area=t['swept_area_upper'],proof=t)
