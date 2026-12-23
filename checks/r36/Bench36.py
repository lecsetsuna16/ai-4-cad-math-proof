"""Rebuild all support masks, verify identity after Bernstein pruning,
then compare complete and early-stopping searches and signed certificates."""
from Quick36 import *
import gc
def eventmap(X,Y):
    # Match each reduced event by the index of a root of a retained polynomial.
    number=Counter();table={}
    for i,(_,_,P) in enumerate(X.nodes):
        for p in P:table[p,number[p]]=i;number[p]+=1
    number.clear();sub=[]
    for l,r,P in Y.nodes:
        image=set()
        for p in P:image.add(table[p,number[p]]);number[p]+=1
        i,=image
        assert max(l,X.nodes[i][0])<=min(r,X.nodes[i][1])
        sub.append(i)
    assert sub[0]==0 and sub[-1]==len(X.nodes)-1 and sub==sorted(set(sub))
    return sub
def expand(m,J):
    out=0
    while m:
        a=(m&-m).bit_length()-1;t=m>>a;b=a+(t^(t+1)).bit_length()-2
        l=2*J[a//2]+a%2;r=2*J[(b+1)//2]-b%2
        out|=(1<<(r+1))-(1<<l)
        m=(m>>(b+1))<<(b+1)
    return out
def timed(fun):
    for f in (isolate,primitive,pgcd,sturm,hull,certificates):f.cache_clear()
    gc.collect()
    t=perf_counter();A=fun()
    return A,round(perf_counter()-t,5)
def run():
    d=read('Panel36.json')
    a,sec=timed(lambda:solve(d,False));x,X=a
    print('all',sec,X.info,flush=True)
    b,ts=timed(lambda:solve(d,True));y,Y=b
    print('filtered',ts,Y.info,flush=True)
    J=eventmap(X.Y,Y.Y)
    assert X.m.keys()==Y.m.keys()
    for key,v in Y.m.items():assert expand(v,J)==X.m[key]
    assert x['choice']==y['choice'] and x['prefix_decoder']==y['prefix_decoder']
    for i,j in zip(x['runs'],y['runs']):
        for k in ('ids','universe','reachable','endpoint_common','common','broken'):assert i[k]==j[k]
    out,quick=timed(lambda:fast(d))
    assert out['choice']==x['choice']
    print('fast',quick,'identical masks',len(X.m))
    for item,t in zip(out['tests'],x['runs']):
        assert item['ids']==t['ids']
        if item.get('proof'):assert not t['common']
        if item.get('obstruction'):assert (0,)*len(item['ids']) in t['common']
    y['four_holes']={symbols(k):Y.Y.display(v)for k,v in Y.flat((0,1,2,3)).items() if len(Y.Y.display(v))>1}
    save('Choice36.json',y);save('Short36.json',out)
    save('Bench36.json',dict(all=X.info,filtered=Y.info,all_s=sec,filtered_s=ts,quick_s=quick,aligned=len(J),masks=len(X.m)))
if __name__=='__main__':run()
