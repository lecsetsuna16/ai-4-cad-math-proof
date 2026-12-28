"""Build all synthetic R50 results. Public data, exact rational arithmetic."""
from Metric50 import *
from Chord50 import spatial
from Guard50 import report,quant_guard
from Seam50 import example,seamplan,mismatched
from time import perf_counter
import sys
from collections import Counter
TARGETS=[F(5),F(1),F(1,5)]

def rflip(g,row):
    # Last ellipse is centered; its quadrant 3 runs from north toward east.
    e,parts=list(paths(g,row))[-1]
    j,l,r=next(z for z in parts if z[0]==3)
    a,b=arc(e,j,l),arc(e,j,r)
    for k in range(1,60):
        v0=add(a,scale(F(1,2**k),sub(b,a)))
        u,v=v0
        # Direct evaluation of the R physical height difference via homogeneous controls.
        Z=g['points'];bases=lambda x:[(1-x)**2,2*x*(1-x),x*x]
        weights=[t[3]*x*y for t,(x,y) in zip(Z,product(bases(u),bases(v)))]
        E=3+9*weights[4]/sum(weights)
        if E>5:
            return dict(toward=F(1,2**k),uv=v0,z_um=E,difference_nm=1000*(E-5))
    raise ArithmeticError('unproved')
def sampleloss():
    # 101 adjacent degree-4 Bernstein strips. All four boundaries and their first derivatives agree.
    # Sample index 2*i or 2*i+1 is one of two halves of rectangle i.
    n=101
    order=[(37*i+17)%(2*n) for i in range(100)]
    j=min(set(range(n))-{v//2 for v in order})
    return dict(spans=n,chosen=order,omitted=j,degree=[4,4],repeated_U=4,
      local_ctrl_index=[4*j+2,2],height_um=F(6*64,9),witness=[F(2*j+1,2*n),F(1,2)])
def exact_interior(g):
    # malformed pair with a common diagonal and a changed off-diagonal control
    B,P=next(blocks(g));p,q=g['degrees']
    a=tri(P,p,q);b=tri(P,p,q,True)
    b[0,0]=add(b[0,0],(F(1,100),0,0,0))
    assert all(a[i,p+q-i]==b[p+q-i,i] for i in range(p+q+1))
    try:
        valid=(back(a,p,q)==back(b,p,q,True))
    except ValueError:valid=False
    assert not valid
    return dict(box=B,increment_mm_w=F(1,100),where=[0,0],common_diagonal=True,consistent=valid)
def build(d):
    t=perf_counter()
    d.mkdir(exist_ok=True)
    if list(d.iterdir()):raise FileExistsError('use empty output')
    G=cases();save(d,'Panels50.json',G)
    save(d,'Algebra50.json',dict(ranks=tests(),conflict=exact_interior(G['T']),loss=sampleloss()))
    seams=example()
    seamres=[seamplan(v) for v in [None]+TARGETS]
    save(d,'Seam50.json',dict(source=seams,plans=seamres,independent=mismatched()))
    sizes={};exp={};Q={}
    for k,g in {**G,'A':seams['A'],'B':seams['B']}.items():
        sizes[k],exp[k]=core(g)
        Q[k]=[qbound(g,b,b+2) for b in (12,16,20,24)]
    T=read('Atlas')['T']['chart']
    Q['T4']=[]
    for b in (12,16,18,20,22,24,26):
        vals=[qbound(panel(T,(F(3,8),F(3,8),F(2*i+1,16))),b,b+2) for i in range(8)]
        Q['T4'].append(dict(xyz_bits=b,w_bits=b+2,per_slot=vals,
             radius=max(v['joint_um'] for v in vals),snapshot_B=(30*(3*(b+4)+b+3)+7)//8))
    save(d,'Expanded50.json',exp);save(d,'Sizes50.json',sizes)
    save(d,'XYZLines50.json',{k:spatial(k,g) for k,g in G.items()})
    H=t_caps();fine=refined_caps()
    save(d,'Tiles50.json',dict(full=H,tiled=fine))
    table=[];costs=[];flips=[]
    def submit(k,g,L,mode,tol=None,stage='',charge=F(0)):
        r=makeplan(k,g,L,mode,None if tol is None else tol-charge,charge)
        i=len(table);table.append(r)
        bits,b,payload,proof=bytesizes(g,r)
        name=mode+stage
        costs.append([i,k,name,tol or '',r['n'],r['lower_count'] or '',r['geometry_lower_um'],
            r['total_upper_um']+charge,bits,b,payload,proof,r['arc_checks']])
        if k=='R':flips.append(dict(row=i,**rflip(g,r)))
    for k,g in G.items():
        L=limits(k,g)
        submit(k,g,L,'ratio')
        for tau in TARGETS:submit(k,g,L,'local',tau)
    g=G['T'];lim=limits('T',g,True)
    multi=mix(H,lim);refined=finer(fine,lim)
    for mode,L,stage in [('global',lim,''),('local',lim,''),('mixed',multi,'_root'),('mixed',refined,'_tiles')]:
        for t0 in TARGETS:submit('T4',g,L,mode,t0,stage)
    for q in Q['T4']:
        if max(a[2] for a in refined[2])+q['radius']>F(1,5):
            q['status']='position_reserve_exhausted';continue
        q['status']='proved';q['row']=len(table)
        submit('T4Q',g,refined,'mixed',F(1,5),'_'+str(q['xyz_bits']),q['radius'])
    save(d,'Trees50.json',table);save(d,'Flips50.json',flips)
    save(d,'Rounding50.json',Q)
    # CSV uses exact fractions. Units of segment terms are micrometres.
    (d/'Costs50.csv').write_bytes(('\n'.join([','.join(map(str,r)) for r in
        [['id','panel','rule','tau_um','hole_chords','necessary','geometry_lower_um','cap_um',
          'tree_bits','tree_B','polygon_B','proof_B','arc_panels_final']] +costs])+'\n').encode())
    save(d,'Guard50.json',dict(loops=report(d),rounding=quant_guard()))
    for r in costs:
        print(*r[:6],round(float(r[6]),6),round(float(r[7]),8),*r[9:12])
    print('seconds',round(perf_counter()-t,3))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    build(Path(sys.argv[1]))
