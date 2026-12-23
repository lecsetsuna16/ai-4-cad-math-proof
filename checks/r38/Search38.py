"""Domain-aware strategy synthesis. One-sided AND/OR certificates, with a
mechanical stop at a known budget. The classes and labels are inferred from
the public problem, never supplied as the identity of the actual receiver."""
from Cuts38 import *
from Policy37 import DP

class Guided:
    def __init__(self,m,B,guide='cheap'):
        self.m=m;self.limit=B;self.mode=guide;self.req,self.p=grid(m)
        self.count=Counter();self.failed={};self.tree=None;self.owner={}
        if guide in ('ac','route','max'):
            a=Atlas(m,B,maximal=guide=='max')
            v,r,_=a.prune(mode='route'if guide=='route'else'ac')
            self.count.update(leaves=len(a.leaves),masks=a.sets,visits=r['work'])
            for t,g,i in v:self.owner[t]=self.owner.get(t,0)|g
            # A submask T can occur at a prefix only if the row has some
            # compatible surviving superset. Build that union by subset DP.
            for k in range(len(m.actions),0,-1):
                for T,U in list(self.owner.items()):
                    if T.bit_count()==k:
                        for j in bitids(T):
                            self.owner[T^(1<<j)]=self.owner.get(T^(1<<j),0)|U
        self.frames={}
    def legal(self,T,S):
        if self.mode=='cheap':return scalar_cost(self.p,T)<=self.limit
        return not S&~self.owner.get(T,0)
    def try_cell(self,S,T):
        m=self.m
        if m.stop(S):return m.stop(S)
        if (S,T) in self.failed:
            self.count['hits']+=1;return
        self.count['expanded']+=1
        if not self.legal(T,S):
            self.failed[S,T]=[];return
        candidates=[]
        for q,parts in enumerate(m.parts):
            k=self.req[q]&~T
            if not k:continue
            self.count['checked']+=1
            if not self.legal(T|k,S):continue
            G=sorted(((S&v,r)for r,v in parts.items()if S&v),
                     key=lambda w:(int(not m.stop(w[0])),w[0].bit_count()),reverse=True)
            if len(G)<2:continue
            n=S.bit_count();v=G[0][0].bit_count()if not m.stop(G[0][0]) else 0
            u=scalar_cost(self.p,k)
            candidates.append((0 if not v else 1,Q(u,n-v),q,G))
        proof=[]
        for _,score,q,G in sorted(candidates):
            self.count['questions']+=1;children=[]
            for group,r in G:
                t=self.try_cell(group,T|self.req[q])
                if t is None:
                    proof.append([q,r]);break
                children.append([r,t])
            else:return [m.names[q],children]
        self.failed[S,T]=proof
    def run(self,archive=False):
        self.tree=self.try_cell(self.m.all,0)
        r=dict(guide=self.mode,budget=self.limit,stats=dict(self.count),digest=digest(self.m))
        if self.tree is not None:
            metrics,P=replay(self.m,self.tree)
            assert metrics['worst']<=self.limit
            t,bad=separate(self.m,P,Counter())
            # Reorder by the first eligible global test; answers still suffice.
            assert not bad and replay(self.m,t)[0]['worst']<=self.limit
            r.update(status='YES',tree=self.tree,tree_stat=metrics,portfolio=[hex(w)for w in P])
        else:
            r.update(status='NO',states=len(self.failed))
            if archive:r['proof']=[[hex(u),t,w] for (u,t),w in self.failed.items()]
        return r
def optimum(m):
    # No prior optimal value. Try an uncharged greedy route (only on the
    # public table); bisect the integral cost and retain matching witnesses.
    gen=Guided(m,sum(a.cost for a in m.actions));u=gen.run()
    if u['status']=='NO':return None
    hi=u['tree_stat']['worst'];lo=-1
    track=[[gen.limit,hi,u['stats']]]
    while hi-lo>1:
        b=(hi+lo)//2;T=Guided(m,b).run()
        track.append([b,T.get('tree_stat',{}).get('worst'),T['stats']])
        if T['status']=='NO':lo=b
        else:
            u=T;hi=u['tree_stat']['worst']
    return hi,u,track
def quote(m,B):
    if B<0:return dict(status='negative')
    return Guided(m,B).run(archive=True)
def receive(m,r,h):
    t=r['tree'];S=m.all;T=0;P,p=grid(m)
    for a in h:
        if type(t)==str:raise ValueError('already terminal')
        i=m.names.index(t[0]);S&=m.parts[i].get(a,0);T|=P[i]
        if not S:return dict(decision='conflict',paid=scalar_cost(p,T))
        t=dict(t[1])[a]
    v=m.stop(S)
    if v is not None:assert v==t
    return dict(decision=v or 'ask',remaining=S.bit_count(),paid=scalar_cost(p,T),
                next=None if v else t[0],price=0 if v else scalar_cost(p,P[m.names.index(t[0])]&~T))
def main():
    import sys
    if len(sys.argv)>1:
        n=sys.argv[1];m=make(n)
        p=optimum(m)
        if p is None:print('inseparable');return
        hi,r,_=p
        print(json.dumps(dict(worst=hi,**receive(m,r,[int(a)if a!='U'else a for a in sys.argv[2:]]))))
        return
    out={}
    for n in CASES:
        m=make(n);v,T,t=optimum(m)
        u=quote(m,v-1)
        d=DP(m,True);f=d.solve();assert min(x[0] for x in f)==v
        print(n,v,u['states'],T['stats'],len(d.memo),d.work['partitions'],flush=True)
        out[n]=dict(V=v,lower=u,upper=T,history=t)
    save('Search38.json',out)
if __name__=='__main__':main()
