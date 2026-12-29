"""Thresholds are independent. An angle is specified by its tangent for 0 <= angle < pi/2."""
from Edge51 import *
from Check51 import run,topology,Stop
import json,sys

def checkcap(m,t):
    if 'best' not in m:return 'unknown'
    if m['best']['sq']>t*t:return 'fail'
    if m['upper2']<=t*t:return 'pass'
    return 'unknown'
def distances(g,k,pairs,L):
    # Three registers. Report both traces against E and against one another.
    Z=[[],[],[]]
    for l,r in zip(L,L[1:]):
        m=(l+r)/2
        P=[jet(g['faces'][name],Cpoly(u['pc'],m),m)[0] for name,u in pairs]+[Cpoly(g['edges'][k]['space'],m)]
        for j,(a,b) in enumerate(((0,1),(0,2),(1,2))):
            x,y=P[a],P[b]
            M=vsub(vc(x[:3],y[3]),vc(y[:3],x[3]))
            Z[j].append(dict(start=l,end=r,grade='gap',ratio=reduce_frac(norm2(M),sq(mul(x[3],y[3])))))
    return list(map(extrema,Z))
def review(g,um,ta,curv):
    um,ta,curv=map(Q,(um,ta,curv))
    assert min(um,ta,curv)>=0
    R=run(g);U=topology(g)[0];dec={}
    for k,e in g['edges'].items():
        h=R['edges'][k];r=h['result'];z=r['grade'];intent=e.get('intent','unknown')
        a=dict(exact=z,intent=intent,position='pass')
        if z=='gap':
            maps=distances(g,k,U[k],h['cuts'])
            a.update(position=min([checkcap(m,um/1000) for m in maps],key=['fail','unknown','pass'].index),
                gap_brackets_mm=[u['bracket'] for u in maps],pairs=[h['charts'],[h['charts'][0],'edge'],[h['charts'][1],'edge']])
        if intent=='smooth':
            a.update(angle=('unknown' if z=='gap' else 'fail' if z=='opposed' else checkcap(r,ta) if z=='G0' else 'pass'),
                curvature=('pass' if z=='G2' else checkcap(r,curv) if z=='G1' else 'unknown'))
            if 'bracket' in r:a.update(first_fault_unit=r['unit'],range=r['bracket'],witness=r['best']['witness'])
        elif intent!='fold':
            a.update(design='unknown')
        dec[k]=a
    return dict(tolerance=[um,ta,curv],topology=R['topology'],internal=R['internal'],shell=R['global_check'],glued=R['glued'],decisions=dec)
def twisted():
    from Shell51 import net,line
    # On y=0, the conormal frame rotates around the common x tangent.
    # Both tensors have trace zero; after transport the two off-diagonal terms have opposite signs.
    k=Q(1,250)
    p,q=[net(1,1,lambda u,v:(u,s*v,k*u*v,1),sense=s) for s in (1,-1)]
    x=line((0,0),(1,0));e=line((0,0,0),(1,0,0))
    h=extrema(restriction(p,q,x,x,e))
    assert h['grade']=='G0' and checkcap(h,Q(1,100))=='pass'
    assert h['best']['sq']==(2*k/(1-k*k))**2
    assert 2*k>Q(3,500)
    return dict(positive=p,negative=q,pc=x,common=e,angle=h,tan_cap=Q(1,100),
        rotated_jump_per_mm=2*k,at=0,curvature_cap=Q(3,500))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    try:
        z=review(json.load(open(sys.argv[1],encoding='utf8')),*sys.argv[2:])
    except Stop as e:z=dict(incomplete=e.args[0])
    except (TypeError,ValueError,KeyError,IndexError,AssertionError,ZeroDivisionError) as e:
        z=dict(incomplete='unsupported or not certified',detail=str(e))
    print(json.dumps(z,default=str))
