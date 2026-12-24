"""Second Pareto point: at most THREE different disclosed motion coefficients.
No control outside the three may be probed even once. The choice of three may be adaptive."""
from Continuous43 import *
def run():
    t=time.perf_counter();root=('',)*4;P=[];indices={}
    def store(a,w,h):
        key=a,w,h
        if key not in indices:
            sign,proof=gate(*key);assert sign
            indices[key]=len(P);P.append((*key,sign,proof))
        return indices[key]
    def pair(a,b,w=4032):
        assert gate(a,w,9)[0]==-1 and gate(b,w,11)[0]==1
        return [store(a,w,9),store(b,w,11)]
    def actions(s):
        return [i for i,p in enumerate(s)if p or s.count('')>1]
    def leaf(s):
        a,b,k=parts(s);over=gate(a,4096,9)[0]==1;under=gate(b,3968,11)[0]==-1
        if over and under:return dict(conflict=[store(a,4096,9),store(b,3968,11)])
        if over:
            h=tuple(x-(not flag) for x,flag in zip(b,k))
            if gate(h,3968,11)[0]!=1:return None
            return dict(reject=store(a,4096,9),valid=store(h,3968,11))
        if under:
            if gate(a,4095,9)[0]!=-1:return None
            return dict(accept=store(b,3968,11),valid=store(a,4095,9))
    def trial(levels):
        @lru_cache(None)
        def visit(s,r):
            if cap(s):
                L=leaf(s)
                if L:return L
            if r<=0:return None
            for i in sorted(actions(s),key=lambda k:(len(s[k]),k)):
                if len(s[i])>=levels[i]:continue
                Z={}
                for j in (0,1):
                    if valid(i,s[i]+str(j)):
                        a=visit(nxt(s,i,j),r-1)
                        if a is None:break
                        Z[str(j)]=a
                else:return dict(ask=i,children=Z)
        return visit(root,sum(levels) if min(levels)==0 else 14)
    A=trial((5,5,5,5));assert A
    print('adaptive upper',len(P),round(time.perf_counter()-t,2),flush=True)
    J=None
    for n in range(14,19):
        for k in sorted((q for q in allocations(n)if min(q)==0 and max(q)<=6),key=lambda a:sum(i*i for i in a)):
            B=trial(k)
            if B:J=k;break
        if J:break
    assert J
    print('static upper',J,len(P),round(time.perf_counter()-t,2),flush=True)
    @lru_cache(None)
    def evade(s,r):
        if not r:return refute(s,4032)!=None
        for i in actions(s):
            if not any(valid(i,s[i]+str(x)) and evade(nxt(s,i,x),r-1)for x in (0,1)):return False
        return True
    assert evade(root,13)
    G={};L=set()
    def collect(s,r):
        p=','.join(s)
        if p in G:return
        if not r:
            a,b=refute(s,4032);G[p]=dict(pair=pair(a,b));L.add((a,b,4032))
        else:
            Q={};G[p]=dict(choice=Q)
            for i in actions(s):
                v=next(x for x in (0,1) if valid(i,s[i]+str(x))and evade(nxt(s,i,x),r-1))
                Q[i]=v;collect(nxt(s,i,v),r-1)
    collect(root,13);print('lower nodes',len(G),len(L),'proofs',len(P),round(time.perf_counter()-t,2),flush=True)
    def equal(a,b,k):return all((x+2*M)*2**i//(16*M)==(y+2*M)*2**i//(16*M)for x,y,i in zip(a,b,k))
    def library(k):
        for a,b,w in sorted(L):
            if equal(a,b,k):return a,b,w
    def find(k):
        # Search one admissible box per allocation. Work first at a capped precision.
        for trial in [4,5,6]:
            Z=tuple(min(x,trial)for x in k)
            for s in cells(Z):
                a,b,flags=parts(s)
                h=tuple(x-(not j)for x,j in zip(b,flags))
                # Keep high-precision tested coordinates identical at the lower or last possible value.
                ii=[i for i in range(4)if k[i]>trial]
                for m in product([0,1],repeat=len(ii)):
                    p,q=list(a),list(h)
                    for i,y in zip(ii,m):p[i]=q[i]=h[i]if y else a[i]
                    p=tuple(p);q=tuple(q)
                    for w in [3968,4032,4095]:
                        if gate(p,w,9)[0]==-1 and gate(q,w,11)[0]==1:return p,q,w
    lower={};fail=[]
    for k in allocations(sum(J)-1):
        if min(k):continue
        z=library(k) or find(k)
        if not z:fail.append(k);continue
        a,b,w=z;assert equal(a,b,k);L.add(z);lower[','.join(map(str,k))]=pair(a,b,w)
    print('static coverage',len(lower),'failed',len(fail),fail[:6],round(time.perf_counter()-t,2),flush=True)
    U=(M*22//5,)*4;assert gate(U,3968,11)[0]==1
    supports=[]
    for I in __import__('itertools').combinations(range(4),2):
        g=tuple(x if i in I else 0 for i,x in enumerate(U))
        supports.append([I,pair(g,U,3968)])
    out=dict(policy=A,library=P,worstLower=G,static=J,fixedPlan=B,staticLower=lower,unresolved=fail,polePairs=supports)
    Path('Trade43.json.gz').write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':run()
