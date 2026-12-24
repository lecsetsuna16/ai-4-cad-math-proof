"""Refined address space and an exact tolerance certificate.
A finite failure is certified by exceptions, never by failed local optimization."""
from Atlas44 import *
def grid(n):return [(F(i,n),F(j,n))for i,j in product(range(n//2+1),repeat=2)if i+j and legal(F(i,n),F(j,n))]
def bad(z,rows):
    return sum(1<<i for i,r in enumerate(rows)if slack(z,r)<0)
def mincover(cuts):
    U=(1<<len(cuts))-1
    cols={i:sum(1<<j for j,c in enumerate(cuts)if c>>i&1)for i in sorted({i for c in cuts for i in bits(c)})}
    @lru_cache(None)
    def search(u,b):
        if not u:return ()
        if not b:return
        rem=sorted(bits(u),key=lambda j:cuts[j].bit_count())
        pack=0;used=0
        for j in rem:
            if not cuts[j]&used:
                pack+=1;used|=cuts[j]
        if pack>b:return
        q=rem[0];pool=list(bits(cuts[q]))
        seen=[]
        for i in sorted(pool,key=lambda i:-(cols[i]&u).bit_count()):
            if any(not (cols[i]&u)&~m for m in seen):continue
            seen.append(cols[i])
            r=search(u&~cols[i],b-1)
            if r is not None:return (i,)+r
    for b in range(24):
        x=search(U,b)
        if x is not None:return sorted(x)
    raise ValueError('unresolved')
def trial(n,t):
    Q0=grid(n);R0=list(map(row,Q0));C={};tr=[]
    # Greedy row generation in batches. Only vertices of the current relaxation.
    for _ in range(1000):
        J=mincover(prune(C))
        V=vertices(H,[R0[i]for i in J])
        W=[z for z in V if all(slack(z,R0[i])>=0 for i in J)and rad(z,t.numerator,t.denominator)>0]
        tr.append([J,len(W)])
        if not W:break
        old=len(C)
        for z in W:
            m=bad(z,R0);assert not any(m>>i&1 for i in J)
            C.setdefault(m,z)
        if 0 in C:J=None;break
        assert len(C)>old
    else:raise ValueError('unresolved')
    cuts=prune(C)
    # Use strict feasible rationals for the lower bound, including cells at excluded endpoints.
    W=[]
    for c in cuts:
        a,b,e,h=C[c]
        for l in range(1,150):
            # x*lambda+(1-lambda)*anchor, anchor=(1/4,1/4,1/5)
            s=2**l-1
            x=primitive([s*a*20+5*h,s*b*20+5*h,s*e*20+4*h,h*20*(s+1)])
            if (bad(x,R0)==c and rad(x,t.numerator,t.denominator)>0 and
                 all(slack(x,y)>0 for y,_ in H)):break
        else:raise ValueError
        W.append(x)
    print(n,t,'opt',J,'iterations',len(tr),'cuts',len(C),len(cuts),flush=True)
    return dict(n=n,t=str(t),chosen=J,positions=[Q0[i]for i in J]if J else [],lower=W,trace=tr)
def run():
    out=[trial(n,t) for n,t in [(8,F(1,100)),(16,F(1,100)),(16,F(1,125)),(16,F(1,64)),(8,F(1,64))]]
    Path("Fine44.json").write_text(json.dumps(out,default=str,indent=1))
if __name__=="__main__":run()
