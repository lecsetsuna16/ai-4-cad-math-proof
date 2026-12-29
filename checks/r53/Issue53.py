"""Build geometry and algebra certificates. Public synthetic inputs only."""
from Domain53 import *
from Grid53 import extract,Grid
from Topology53 import dock
from Atlas53 import solve
from Ray53 import seed,annulus
import NormalAudit53,Rate53,Regress53
def write(d,name,v):
    (d/(name+'53.json')).write_bytes(Rate53.pack(v)+b'\n')
def test(d):
    t=perf_counter();d.mkdir(exist_ok=True)
    assert not list(d.iterdir())
    write(d,'Normal',NormalAudit53.run());write(d,'Regression',Regress53.regress())
    L=Rate53.prepare();write(d,'Pick',L);C=Rate53.scan(L);write(d,'Cost',C)
    m=json.loads((ROOT/'input/Fixture53.json').read_bytes());f=extract(m);a=Grid(m,f['layout'])
    r=solve(a,5)
    write(d,'Grid',dict(profile=f,tree=r,ray=seed(a)));assert not r['unknown']
    # reverse a single use: supply countercheck distinct from the positive network
    from copy import deepcopy
    bad=deepcopy(m);bad['faces'][min(bad['faces'])]['loops'][0][0]['sign']*=-1
    try:extract(bad)
    except AssertionError:pass
    else:raise AssertionError('mutation accepted')
    g,H=read();D=dock(g)
    for key in ('original','half16','pick16','mother16'):
        if key=='half16':g,r=read('Wire52-09.bin')
        elif key=='original':r=H
        else:
            mode=key[:-2]
            data=Rate53.encode(mode,16,L);(d/(key+'.bin')).write_bytes(data)
            r=Rate53.decode(mode,16,L,data)
        if key!='original':D=dock(g,r)
        A=Atlas(g,r);z=solve(A,7 if key!='original' else 6);a=annulus(A,g,r)
        assert not z['unknown'] and a['outward']
        write(d,key,dict(profile=D,ray=a,tree=z))
        if key=='original':
            s=solve(Atlas(g,H),6,False)
            write(d,'baseline',dict(counts=s['counts'],unknown=s['unknown']))
        print(key,'outward',a['axis'],a['sign'],len(a['word']),'elapsed',round(perf_counter()-t,2),flush=True)
        A.ring.cache_clear();A.shift.cache_clear();A.enlarge.cache_clear()
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    test(Path(sys.argv[1]))
