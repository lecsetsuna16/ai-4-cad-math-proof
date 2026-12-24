"""Continuous-library lower bound. An optimistic column has the right to be
infinite-precision on every coordinate reaching the cap. No inconclusive column is a real source."""
from Pairs44 import *
from Search43 import cap,parts,nxt
import sys,time
def run(N):
    uppers={};neg=[];off=[];root=('',)*4;idx={};cert=[]
    def remember(key):
        if key not in idx:
            s,v=gate(*key)
            idx[key]=len(cert);cert.append([*key,s,v])
        return idx[key]
    @lru_cache(None)
    def bound(s):
        l,h,f=parts(s)
        if gate(l,4096,9)[0]==1:return (l,4096,9)
        if gate(h,3968,11)[0]==-1:return (h,3968,11)
    def prove(s,j):
        flag=bound(s)
        if flag:return flag
        acts=[i for i in range(4)if len(s[i])<j[i]]
        if not acts:return None
        i=min(acts,key=lambda i:(len(s[i]),i))
        d={}
        for w in (0,1):
            if not valid(i,s[i]+str(w)):continue
            r=prove(nxt(s,i,w),j)
            if r is None:return None
            d[w]=r
        return [i,d]
    def save(r):return remember(r)if isinstance(r,tuple)else [r[0],{k:save(z)for k,z in r[1].items()}]
    family={};t0=time.perf_counter()
    for j in sorted(product(range(N+1),repeat=4),key=lambda j: (sum(j),j)):
        q=tuple(k if k<N else 11 for k in j)
        if sum(q)<11:continue
        if any(le(z,j)for z in neg):continue
        r=prove(root,j)
        if r is None:family[mask(q)]=q;continue
        neg.append(j);uppers[','.join(map(str,j))]=save(r)
    print('certified allocations',len(neg),'optimistic',len(family),'geometry',len(cert),bound.cache_info(),round(time.perf_counter()-t0,3),flush=True)
    opt=cover(family);print('minimum',len(opt),opt)
    path='Envelope44.json.gz'
    Path(path).write_bytes(gzip.compress(json.dumps(dict(depth=N,proof=uppers,library=cert,budget=len(opt),optimistic=opt),separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':run(int(sys.argv[1])if len(sys.argv)>1 else 11)
