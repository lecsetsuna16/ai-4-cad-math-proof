"""Budget 11 with a bound on reply rounds. First propose a three-batch policy,
then adversarially test every possible first batch with one batch remaining."""
from Continuous43 import *
from math import prod
def nexts(s,k):
    return product(*([z for z in cells1(i,len(p)+n) if z.startswith(p)] for i,(p,n) in enumerate(zip(s,k))))
@lru_cache(None)
def propose(s,r):
    if cap(s):return ()
    n=11-sum(map(len,s))
    if r<=0 or n<=0:return None
    for q in ([n] if r==1 else range(max(1,n//r),n+1)):
        for J in sorted(allocations(q),key=lambda u:sum((i+len(p))**2 for i,p in zip(u,s))):
            if all(i+len(p)<=4 for i,p in zip(J,s))and all(propose(v,r-1)!=None for v in nexts(s,J)):return J
    return None
@lru_cache(None)
def hard(s):
    return refute(s,4032)
def run():
    t=time.perf_counter()
    library=[];used={}
    def save(x,w,h):
        key=x,w,h
        if key not in used:
            k,z=gate(*key);assert k
            used[key]=len(library);library.append((x,w,h,k,z))
        return used[key]
    def tree(s,r):
        J=propose(s,r);assert J!=None
        if J:return dict(buy=J,reply={','.join(y):tree(y,r-1)for y in nexts(s,J)})
        a,b,z=parts(s);L=gate(a,4096,9)[0];H=gate(b,3968,11)[0]
        g=save(a,4096,9)if L==1 else None;u=save(b,3968,11)if H==-1 else None
        if g!=None and u!=None:return dict(conflict=[g,u])
        if g!=None:
            bad=tuple(t-(not c)for t,c in zip(b,z))
            assert gate(bad,3968,11)[0]==1
            return dict(reject=g,valid=save(bad,3968,11))
        assert u!=None and gate(a,4095,9)[0]==-1
        return dict(accept=u,valid=save(a,4095,9))
    upper=tree(('',)*4,3)
    print('batch entry',upper['buy'],propose.cache_info(),round(time.perf_counter()-t,2),flush=True)
    excluded={};pairs={};fail=[]
    for n in range(12):
        for J in allocations(n):
            Z=sorted(list(allocations(11-n)),key=lambda k:sum((a+b)**2 for a,b in zip(J,k)))
            # Only one realizable first reply is required per first batch.
            for p in cells(J):
                refs=[]
                for k in Z:
                    s=next((y for y in nexts(p,k)if hard(y)),None)
                    if s is None:break
                    refs.append(s)
                else:
                    excluded[','.join(p)]=[','.join(s)for s in refs]
                    for s in refs:
                        if ','.join(s) not in pairs:
                            g,b=hard(s);pairs[','.join(s)]=[save(g,4032,9),save(b,4032,11)]
                    break
            else:fail.append(J)
        print(n,len(excluded),len(pairs),len(library),len(fail),round(time.perf_counter()-t,2),flush=True)
    print('unresolved',fail[:5])
    out=dict(policy=upper,excluded=excluded,pairs=pairs,library=library,failed=fail)
    Path('Batch43.json.gz').write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':run()
