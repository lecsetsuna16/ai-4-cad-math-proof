"""One-input geometry verifier. Does not import a constructor, matrix search or analytic inverse.
Use 'half', 'duct file.json' or 'grid file.json'. No other outcomes inferred from exceptions."""
from Domain53 import ROOT,Read52,Atlas,Q,json,sys
from Topology53 import dock
from Grid53 import Grid,extract
from Atlas53 import solve
from Ray53 import annulus,seed
def run(mode,path=None):
    if mode=='grid':
        g=json.loads(path.read_bytes());p=extract(g);A=Grid(g,p['layout'])
    elif mode in ('half','duct'):
        if mode=='half':
            g,H=Read52.receive(ROOT/'input/R52/evidence','Wire52-09.bin')
            p=dock(g,H)
        else:
            g=json.loads(path.read_bytes());p=dock(g);H=[g['faces'][n]['H'] for n in ('north','south')]
        A=Atlas(g,H)
    else:raise ValueError('unsupported')
    t=solve(A,7)
    if t['unknown']:return dict(status='unverified',unknown=t['unknown'])
    h=seed(A) if mode=='grid' else annulus(A,g,H)
    return dict(status='embedded',orientation='outward' if h['outward'] else 'inward',profile=p,ray=h,tree=t)
if __name__=='__main__':
    from pathlib import Path
    if not __debug__:raise RuntimeError
    try:d=run(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else None)
    except (KeyError,IndexError,StopIteration,AssertionError,ArithmeticError,TypeError,ValueError,AttributeError) as err:
        d=dict(status='unverified',stage=type(err).__name__,details=str(err))
    print(d.get('status'),d.get('orientation'),d.get('details',''))
    if len(sys.argv)>3:
        with open(sys.argv[3],'x',encoding='ascii') as out:json.dump(d,out,default=str)
