"""Decode a portable task-independent T representative, without opening raw controllers."""
import sys
from pathlib import Path
from fractions import Fraction as F
from math import isqrt
from Surface49 import actual,delta,Trim,wire,vec,json

def restore(path,bits):
    if len(bits)!=4 or any(k not in '01' for k in bits):
        raise ValueError('Supply flag and three field-s bits')
    # Public codebook and universal upper certificates only.
    r=json.loads((path/'Atlas49.json').read_bytes())['T']
    cell=json.loads((path/'Tube49.json').read_bytes())['T']['at_depth3'][int(bits[1:],2)]
    assert cell['pref']==['01','01',bits[1:]]
    g=r['chart'];h=int(bits[0]);top=r['atlas']
    top['loops']=[l for l in top['loops'] if l['id']!='Lo' or h]
    for l in top['loops']:l['exists']=True
    param=tuple(F(2*int(t,2)+1,2<<len(t)) for t in cell['pref'])
    P=actual(g,param)
    return dict(frame='registered_mm',network=P,ordered_knot_vectors=g['knots'],degree=g['deg'],
        topology=top,cap_um=cell['maxima'][0],du_dv_error_um_per_uv=cell['maxima'][1:]),g,h

def inspect(path,bits,q):
    out,g,h=restore(path,bits)
    if not Trim(g,h).keep(q):return dict(uv=q,retained=False)
    e=delta(g,out['network'],q)
    a,b,c=e
    support=(2*a+3*b+6*c)/7
    # A second task: signed projection at this registered point, unit direction (2,3,6)/7
    err=F(out['cap_um'])
    return dict(uv=q,retained=True,delta_center_um=e,projection_um=[support-err,support+err],
        error_um=err)
if __name__=='__main__':
    p=Path(__file__).with_name('evidence')
    if len(sys.argv)==2: print(wire(restore(p,sys.argv[1])[0]))
    elif len(sys.argv)==4:
        q=vec(sys.argv[2:])
        if any(x<0 or x>1 for x in q):raise ValueError('outside chart')
        print(wire(inspect(p,sys.argv[1],q)))
    else: raise SystemExit('Restore49.py CUT_AND_THREE_BITS [U V]')
