"""One-shot experiment. Only the posterior certificates use true controllers."""
from pathlib import Path
from time import perf_counter
import sys,csv,hashlib
from Peak49 import *
from Dimension49 import rankcert,packed
from Policy49 import Reader,STRATEGIES,MAXREAD,start

def save(d,n,x):
    (d/n).write_bytes((wire(x)+'\n').encode())
def check_frozen():
    for row in (ROOT/'Frozen.txt').read_text().splitlines():
        sha,path=row.split()
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha
def activity(e):
    g=e.g
    # public chart only. Buy bits following the global Lipschitz surrogate.
    out=[]
    for count in range(len(g['prefix'])*2+1):
        x=list(g['prefix'])
        for _ in range(count):
            j=max(range(len(x)),key=lambda i:e.L[i]/(2<<len(x[i])))
            x[j]+='0'
        out.append(dict(depth=list(map(len,x)),upper=sum(a/2**len(s) for a,s in zip(e.L,x))))
    return out

def reconstruction(G):
    res={}
    for k,r in G.items():
        g=r['chart'];reader=Reader(g);e=reader.E;p=g['prefix']
        res[k]=dict(coarse=tube(e,p,None),registered=tube(e,p,None,True),L=reader.L,grid=reader.grid,
         gains=activity(reader),fine=[tube(e,tuple(x+'0'*d for x in p),None) for d in (1,2,4)])
    # All continuous sources. The flag has its own topology cost.
    g=G['T']['chart'];R=Engine(g)
    table=[tube(R,('01','01',format(i,'03b')),None) for i in range(8)]
    assert all(row['maxima'][0]<F(1,5) for row in table)
    # only public extremes and legal dyadic coordinates for this posterior lower
    p=(F(1,4),F(1,4),F(0));b=p[:2]+(F(1023,4096),)
    q=(F(9,64),F(15,64));assert Trim(g,0).keep(q)
    v=tuple(y-x for x,y in zip(delta(g,actual(g,p),q),delta(g,actual(g,b),q)))
    assert sum(t*t for t in v)>F(2,5)**2
    res['T'].update(at_depth3=table,separation=dict(points=[p,b],uv=q,delta_um=v))
    return res
def regression():
    out=[]
    for j,g in enumerate(tests()):
        t=Engine(g)
        p=t.proof([],0,5)
        assert p['verdict']!='unknown'
        z=dict(chart=g,proof=p)
        if j==4:z['cutoff']=t.proof([],0,5,8,800,False)
        out.append(z)
    return out
def variants(G):
    z={}
    for k,row in G.items():
        g=row['chart']
        trans=transpose(g);refine=insert(g,F(3,8));scaled=gauge(g,F(7))
        cases=[]
        for h in [g,trans,refine,scaled]:
            e=Engine(h)
            cases.append(dict(r=estimate(tube(e,h['prefix'],None))[0],
                         blocks=len(e.blocks),n=len(h['terms']['0']),chart_bytes=len(wire(h).encode()),
                         law_sha256=hashlib.sha256(wire(h).encode()).hexdigest()))
        z[k]=dict(methods=['input','swap','insert_3_8','gauge_7'],checks=cases)
    return z

def flows(G,out):
    results=[];w=worlds(G);runs=[];truth=[];T0=perf_counter()
    for k,obj in G.items():
        g=obj['chart'];R=Reader(g)
        for j,(name,x,h) in enumerate(w):
            if name!=k:continue
            assert all(code(q,len(s))==s for q,s in zip(x,g['prefix']))
            def service(a,s):
                return h if a=='loop' else int(code(x[a],1+len(s[0][a]))[-1])
            engine=Engine(fixed(g,x))
            for tau in (F(5),F(51,10)):
                base=engine.proof([],h,tau,11,2000)
                assert base['verdict']!='unknown'
                truth.append(dict(row=j,tau=tau,exact=base))
                for m in STRATEGIES:
                    old=R.E.nodes
                    q=R.play(tau,m,service)
                    end=q['terminal']
                    assert end['verdict'] in (base['verdict'],'unknown')
                    st,flag=q['final'];ans=q['history']
                    n=len(ans)
                    # 3-bit field id, 1-bit answer, consecutive depth from cache.
                    runs.append(dict(row=j,tau=tau,method=m,history=ans,proof=end))
                    results.append([k,j,tau,m,base['verdict'],end['verdict'],n,sum(t['tool']=='read_loop' for t,v in ans),
                         4*n,(4*n+7)//8,n if m!='whole' else 1,len(wire(end).encode()),R.E.nodes-old])
                assert all(q[2]==tau for q in results[-5:])
    # cache-dependent node count is separate from price.
    csvout=[['family','path','tau_um','strategy','actual','certified','answer_bits','loop_bits',
              'address_plus_answer_bits','packed_B','logical_rounds','certificate_B','new_nodes_shared_cache']]+results
    save(out,'Actions49.json',runs);save(out,'Evaluation49.json',dict(drivers_and_cut=w,certificates=truth))
    (out/'Costs49.csv').write_bytes(('\n'.join(','.join(map(str,z)) for z in csvout)+'\n').encode())
    print('flows',len(runs),'seconds',round(perf_counter()-T0,3),flush=True)
    for t in [F(5),F(51,10)]:
        for m in STRATEGIES:
            Q=[z for z in results if z[2]==t and z[3]==m]
            print(t,m,[sum(z[6] for z in Q if z[0]==k) for k in G],max(z[6] for z in Q),
                  sum(z[5]=='unknown' for z in Q),sum(z[9] for z in Q))
def main(dest):
    check_frozen()
    dest.mkdir(exist_ok=True)
    assert not list(dest.iterdir())
    t=perf_counter()
    G=define()
    save(dest,'Atlas49.json',G)
    save(dest,'Dimension49.json',dict(ranks={k:rankcert(r['chart']) for k,r in G.items()},packs=packed(G['T']['chart'])))
    save(dest,'Tube49.json',reconstruction(G))
    save(dest,'Variants49.json',variants(G))
    save(dest,'Regression49.json',regression())
    save(dest,'Peaks49.json',proof_suite(G))
    flows(G,dest)
    print('generation seconds',round(perf_counter()-t,3),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable checks')
    main(Path(sys.argv[1]))
