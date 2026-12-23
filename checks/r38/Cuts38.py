"""Lazy mixed-set feasibility. Never prescribes an order on tests in a portfolio.
The master branches on requirements (all members of a group buy one test).
A checker independently tries arbitrary common tests and returns a tree or cuts."""
from Leaves38 import *
class Cap(Exception):pass

def moves(m,S):
    return [q for q,p in enumerate(m.parts) if sum(bool(S&v)for v in p.values())>1]
def separate(m,take,stats):
    bad=[]
    def visit(S):
        stats['separation_groups']+=1
        v=m.stop(S)
        if v:return v
        for j,C in enumerate(m.parts):
            if S&~take[j]:continue
            A=[(a,y&S) for a,y in C.items() if y&S]
            if len(A)<2:continue
            stats['answer_arcs']+=len(A)
            return [m.names[j],[[a,visit(z)]for a,z in A]]
        bad.append(S)
    return visit(m.all),bad
def shrink(m,S,take):
    # Start with opposite labels. Add at most one row for each shared,
    # globally nonconstant test to block it. Then strip single deletions.
    y=S&m.high;z=S&~m.high
    V=(y&-y)|(z&-z)
    for q in moves(m,S):
        if not V&~take[q]:
            h=S&~take[q];assert h
            V|=h&-h
    assert not m.stop(V) and all(V&~take[j]for j in moves(m,V))
    old=0
    while old!=V:
        old=V
        for x in bitids(V):
            W=V^(1<<x)
            if not m.stop(W) and all(W&~take[j]for j in moves(m,W)):V=W
    return V
def replay(m,tree):
    P,p=grid(m);used=[0]*len(m.actions);calls=0;nleaf=0;depth=0
    def walk(S,T,t,d):
        nonlocal calls,nleaf,depth
        calls+=1;depth=max(d,depth)
        if type(t)==str:
            assert m.stop(S)==t and S;nleaf+=1
            return scalar_cost(p,T)
        j=m.names.index(t[0]);assert not T>>j&1
        for z in bitids(P[j]):used[z]|=S
        nodes=dict(t[1])
        groups={r:g&S for r,g in m.parts[j].items()if g&S}
        assert len(groups)==len(t[1]) and set(nodes)==set(groups)
        return max(walk(y,T|P[j],nodes[k],d+1)for k,y in groups.items())
    v=walk(m.all,0,tree,0)
    return dict(worst=v,nodes=calls,leaves=nleaf,depth=depth),used

class Master:
    def __init__(self,m,B,kind,limit=700):
        self.m=m;self.B=B;self.kind=kind;self.full=m.all
        self.pred,self.p=grid(m);self.stats=Counter();self.limit=limit
        self.cuts=[];self.memo=set();self.ct=set();self.owner={};self.k=None
        self.stop=None
        if kind!='raw':
            h=Atlas(m,B,maximal=kind=='max')
            self.stats.update(generated_leaves=len(h.leaves),paid_sets=h.sets)
            if kind=='max':
                leaves=h.leaves
            else:
                leaves,r,_=h.prune(mode=kind)
                self.stats.update(ac_rounds=len(r['sizes'])-1,leaf_visits=r['work'])
            self.stats['after']=len(leaves)
            # Downward closure of affordable portfolios, by descending size.
            Z={}
            for T,S,x in leaves:Z[T]=Z.get(T,0)|S
            self.k=max((z.bit_count()for z in Z),default=0)
            for d in range(self.k,0,-1):
                for T,U in list(Z.items()):
                    if T.bit_count()==d:
                        for j in bitids(T):
                            h=T^(1<<j)
                            Z[h]=Z.get(h,0)|U
            self.owner=Z
            if Z.get(0,0)!=m.all:self.stop='no_leaf'
        else:
            self.k=0;c=0
            for v in sorted(self.p):
                c+=v
                if c>B:break
                self.k+=1
    def allow(self,T):
        if self.kind=='raw':
            if T not in self.owner:self.owner[T]=self.full if scalar_cost(self.p,T)<=self.B else 0
        return self.owner.get(T,0)
    def cut(self,S):
        if S in self.ct:return
        self.ct.add(S)
        def key(q):
            n=max((x&S).bit_count()for x in self.m.parts[q].values())
            return (Q(self.m.actions[q].cost,S.bit_count()-n),q)
        self.cuts.append((S,sorted(moves(self.m,S),key=key)))
    def solve(self,take,blocks):
        self.stats['master_calls']+=1
        if self.stats['master_calls']>self.limit:raise Cap
        if take in self.memo:
            self.stats['cache_hits']+=1;return
        best=None
        possible=[None]*len(self.pred)
        for S,Qset in self.cuts:
            if any(not S&~take[j]for j in Qset):continue
            avail=[]
            for q in Qset:
                self.stats['domain_checks']+=1
                if possible[q] is None:
                    possible[q]=sum(U&self.allow(T|self.pred[q]) for T,U in blocks.items())
                if not S&~possible[q]:
                    avail.append(q)
                    if best and len(avail)>=best[0]:break
            if not avail:
                self.memo.add(take);return
            if not best or len(avail)<best[0]:best=(len(avail),S,avail)
            if len(avail)==1:break
        if best is None:return take
        _,S,avail=best
        for j in avail:
            self.stats['attempts']+=1
            v=list(take)
            for k in bitids(self.pred[j]):v[k]|=S
            b={}
            for T,U in blocks.items():
                if U&~S:b[T]=b.get(T,0)|(U&~S)
                if U&S:
                    Z=T|self.pred[j];b[Z]=b.get(Z,0)|(U&S)
            result=self.solve(tuple(v),b)
            if result is not None:return result
        self.memo.add(take)
    def fill(self,take):
        # Extend a feasible partial assignment only for the separation oracle.
        # Failure of a larger portfolio on a group also cuts the smaller one.
        m=self.m;Z=list(take)
        def grow(S,blocks):
            if m.stop(S):return
            V=[]
            for j,C in enumerate(m.parts):
                groups=[S&r for r in C.values() if S&r]
                if len(groups)<2:continue
                if not S&~Z[j]:
                    V=[(-1,0,j,groups)];break
                if any(U&~self.allow(T|self.pred[j]) for T,U in blocks.items()):continue
                maxmixed=max([u.bit_count()for u in groups if not m.stop(u)],default=0)
                V.append((int(maxmixed>0),Q(m.actions[j].cost,S.bit_count()-maxmixed),j,groups))
            if not V:return
            _,_,j,groups=min(V);self.stats['extensions']+=1
            for k in bitids(self.pred[j]):Z[k]|=S
            for A in groups:
                b={}
                for T,U in blocks.items():
                    if U&A:
                        h=T|self.pred[j]
                        b[h]=b.get(h,0)|(U&A)
                grow(A,b)
        groups={0:m.all}
        for j,T in enumerate(take):
            new={}
            for P,S in groups.items():
                if S&T:new[P|1<<j]=S&T
                if S&~T:new[P]=S&~T
            groups=new
        grow(m.all,groups)
        return tuple(Z)
    def run(self,iterations=40):
        status='OPEN';tree=None;why='iteration_cap'
        if self.stop:
            status='NO';why=self.stop
        else:
            for t in range(iterations):
                self.stats['master_runs']+=1
                try:P=self.solve((0,)*len(self.p),{0:self.full})
                except Cap:
                    why='search_cap';break
                if P is None:
                    status='NO';why='cuts_infeasible';break
                P=self.fill(P)
                tree,bad=separate(self.m,P,self.stats)
                if not bad:
                    status='YES';why='tree';break
                tree=None
                before=len(self.cuts)
                for S in bad:
                    A=shrink(self.m,S,P)
                    assert A.bit_count()<=max(2,self.k+1)
                    self.stats['largest_reduced']=max(self.stats['largest_reduced'],A.bit_count())
                    self.cut(S);self.cut(A)
                assert before<len(self.cuts)
        r=dict(status=status,why=why,budget=self.B,method=self.kind,stats=dict(self.stats),
               cuts=[hex(s)for s,t in self.cuts],pruned_states=len(self.memo),digest=digest(self.m))
        if tree is not None:
            r['tree']=tree;r['tree_stat'],_=replay(self.m,tree)
            assert r['tree_stat']['worst']<=self.B
        return r

def run(name,B,kind):
    m=make(name);return Master(m,B,kind).run()
if __name__=='__main__':
    for n,k in zip(CASES,[4,6,5,8,8,6,4,5,6,7]):
        for b in (k-1,k):
            for mode in ('ac','raw'):
                o=run(n,b,mode)
                s=o['stats']
                print(n,b,mode,o['status'],o['why'],s.get('master_runs'),s.get('master_calls'),len(o['cuts']),flush=True)
