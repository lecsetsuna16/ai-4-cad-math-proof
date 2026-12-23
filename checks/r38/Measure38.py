"""Time certificate generation + verification, including reconstruction of both tables."""
import time,csv,tracemalloc,gc,json
from Demand38 import *
from Verify38 import Judge
from Search38 import Guided
def meter(f):
    gc.collect();s=time.perf_counter()
    out=f();t=time.perf_counter()-s
    gc.collect();tracemalloc.start()
    assert f()==out
    peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
    return out,round(1000*t,4),round(peak/1024,1)
def run():
    V=json.load(open('Search38.json'));Z=[]
    for name in CASES:
        b=V[name]['V']-1
        for kind in ['sparse','full','tree']:
            def build():
                residual.cache_clear()
                m=make(name)
                if kind=='sparse':return sparse(m,b)
                if kind=='full':
                    a=Atlas(m,b)
                    try:c=a.cert()
                    except AssertionError:
                        assert a.prune()[0]
                        return dict(status='OPEN')
                    return dict(c,status='NO')
                return Guided(m,b).run(True)
            out,ms,pk=meter(build)
            vm=vp=0
            if out['status']=='NO':
                def verify():
                    z=Judge(name)
                    if kind=='tree':return z.negative(out,b)
                    return z.local(out,kind=='sparse')
                _,vm,vp=meter(verify)
            size=len(json.dumps(out,separators=(',',':')).encode())if vm else 0
            Z.append([name,b,kind,out['status'],len(out.get('drop',out.get('proof',[]))),size,ms,pk,vm,vp])
        print(*Z[-3])
    with open('Measure38.csv','w',encoding='utf8',newline='')as f:
        W=csv.writer(f);W.writerow('name budget method result records json_bytes build_ms build_KiB verify_ms verify_KiB'.split());W.writerows(Z)
if __name__=='__main__':run()
