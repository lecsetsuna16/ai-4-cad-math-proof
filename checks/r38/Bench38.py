"""Output semantic records and optional wall-time / Python allocator benchmarks.
Every timing builds the public table and any required portfolios from scratch."""
import csv,gc,time,sys,tracemalloc,platform
from Search38 import *
from FirstSplit37 import portfolios
def experiment(name,b,method):
    m=make(name)
    if method=='R37':
        D=DP(m,True);f=D.solve();best=min(f,key=lambda x:(x[0],len(x),x))
        t=D.tree(best)
        def conv(u):
            if 'verdict'in u:return u['verdict']
            return [u['buy'][0],[(k[0],conv(v))for k,v in u['branches']]]
        tree=conv(t);z,zp=replay(m,tree)
        assert z['worst']==best[0]
        return dict(status='EXACT',value=best[0],states=len(D.memo),attempts=D.work['partitions'],tree=tree)
    if method=='new-unpriced':
        v,t,sequence=optimum(m)
        return dict(status='EXACT',value=v,states=sum(a.get('expanded',0) for b,u,a in sequence),
            attempts=sum(a.get('questions',0)for b,u,a in sequence),runs=len(sequence),tree=t['tree'])
    if method=='R37pair':
        v=portfolios(m,b)
        return dict(status='LOWER',value=v['split_bound'],statistics=v)
    if method in ('pair','ac','route','maxac'):
        t=Atlas(m,b,maximal=method=='maxac')
        d=dict(generated=t.terminal,sets=t.sets)
        if method=='pair':return dict(**pairs(t),**d)
        leaves,u,_=t.prune(mode='route'if method=='route'else'ac')
        return dict(status='OPEN'if leaves else'NO',**d,steps=u,remaining=len(leaves))
    if method.startswith('cut-'):
        z=Master(m,b,method[4:]).run();a=z['stats']
        return dict(z,states=a.get('master_calls',0),attempts=a.get('attempts',0),generated=a.get('generated_leaves',0),
                    count=len(z['cuts']))
    if method.startswith('tree-'):
        z=Guided(m,b,method[5:]).run();a=z['stats']
        return dict(z,states=a.get('expanded',0),attempts=a.get('questions',0),generated=a.get('leaves',0))
    raise ValueError(method)
def work(name,v):
    yield 0,'R37'
    yield 0,'new-unpriced'
    yield v,'R37pair'
    for b in [v-1,v]:
        for method in ['pair','ac','maxac','route','cut-raw','cut-ac','tree-ac','tree-cheap']:
            yield b,method
def main():
    timed='--time'in sys.argv
    if timed:print(sys.version,platform.system(),platform.machine())
    output={};timing=[]
    for name in CASES:
        # The exact value sets the two probes. No such input to R37 or new-unpriced.
        truth=experiment(name,0,'R37')['value']
        R=output[name]={}
        for b,k in work(name,truth):
            key=k+'@'+str(b)
            if timed:gc.collect()
            st=time.perf_counter();v=experiment(name,b,k);elapsed=time.perf_counter()-st
            if v['status']=='YES':assert truth<=b
            if v['status']=='NO':assert truth>b
            if v['status']=='EXACT':assert v['value']==truth
            if v['status']=='LOWER':assert v['value']<=truth
            R[key]=v
            if timed:
                gc.collect();tracemalloc.start()
                check=experiment(name,b,k)
                used=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
                assert check==v
                timing.append([name,k,b,truth,v['status'],v.get('value',''),v.get('generated',''),
                 v.get('remaining',''),v.get('count',''),v.get('states',''),v.get('attempts',''),
                 v.get('stats',{}).get('domain_checks',''),round(elapsed*1000,4),round(used/1024,2)])
        print(name,truth,'caps',[k for k,x in R.items()if k.startswith('cut-')and x['status']=='OPEN'],flush=True)
    save('Experiments38.json',output)
    if timed:
        with open('Bench38.csv','w',encoding='utf8',newline='')as f:
            w=csv.writer(f);w.writerow('model method budget optimum status value leaves kept cuts states actions domain_tests wall_ms peak_KiB'.split())
            w.writerows(timing)
if __name__=='__main__':main()
