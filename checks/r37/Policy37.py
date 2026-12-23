"""Minimax batched experiments. Represent policies by tail fee profiles.
No prior. All integer costs are paid when a batch is issued."""
from Geometry37 import *
from itertools import combinations
from collections import Counter
from functools import lru_cache
from time import perf_counter
import sys
EMPTY=(0,0)
def le(a,b):
    return len(a)<=len(b) and all(x<=y for x,y in zip(a,b))
def join(a,b):
    return tuple(max(x,y)for x,y in zip(a,b))+(b if len(b)>len(a) else a)[min(len(a),len(b)):]
def add(front,k,v):
    if any(le(a,k)for a in front):return
    for a in list(front):
        if le(k,a):del front[a]
    front[k]=v
def price(v,L):
    return max((x+(i+1)*L for i,x in enumerate(v)),default=0)
def prepend(c,p):
    return (c+(p[0]if p else 0),)+tuple(c+v for v in p)
def hull(profiles):
    lines=sorted({(i+1,c)for v in profiles for i,c in enumerate(v)})
    T={F(0)}
    for (n,c),(m,b) in combinations(lines,2):
        if n!=m:
            t=F(b-c,n-m)
            if t>0:T.add(t)
    U=sorted(T);out=[]
    for j,x in enumerate(U):
        y=U[j+1]if j+1<len(U)else None
        mid=(x+y)/2 if y!=None else x+1
        v=min(profiles,key=lambda t:(price(t,mid),len(t),t))
        b,m=max(((c,i+1)for i,c in enumerate(v)),key=lambda t:t[0]+mid*t[1])
        assert all(b+m*z==min(price(a,z)for a in profiles) for z in ([x,y]if y!=None else [x,x+1]))
        if out and out[-1][2:]==[b,m,v]:out[-1][1]=y
        else:out.append([x,y,b,m,v])
    return out
class DP:
    def __init__(self,model,serial=False):
        self.m=model;self.memo={};self.serial=serial;self.work=Counter()
    def partitions(self,S,cache):
        # Collapse pure answer cells only for cost computation.
        m=self.m;Z={( (S,),cache):(0,())};best=10**6
        for i,a in enumerate(m.actions):
            c=m.credit(i,cache)
            if not c or c>best:continue
            P=[x&S for x in m.parts[i].values() if x&S]
            if len(P)<2:continue
            for (cells,cp),(fee,B) in list(Z.items()):
                if not cells or fee+c>best or self.serial and B:continue
                if a.field>=0 and cp[a.field]!=cache[a.field]:continue
                V=[]
                for X in cells:
                    for p in P:
                        Y=X&p
                        if Y and not m.stop(Y):V.append(Y)
                V=tuple(sorted(V))
                if V==cells:continue
                np=cp
                if a.field>=0:
                    v=list(cp);v[a.field]=a.depth;np=tuple(v)
                if not V:best=min(best,fee+c);np=EMPTY
                key=V,np;op=(fee+c,B+(i,))
                if key not in Z or op<Z[key]:Z[key]=op
        return [(c,B,cp,cells)for (cells,cp),(c,B) in Z.items() if B and c<=best]
    def solve(self,S=None,cache=EMPTY):
        if S is None:S=self.m.all
        if self.m.stop(S):return {():None}
        if (S,cache) in self.memo:return self.memo[S,cache]
        Q=self.partitions(S,cache);front={}
        # One-batch and then cheaper primitive tests.
        for c,B,new,cells in sorted(Q,key=lambda t:(bool(t[-1]),t[0],len(t[1]),t[1])):
            self.work['partitions']+=1
            if not cells:add(front,(c,),(B,{}));continue
            if any(le(x,(c+1,c+1)) for x in front):continue
            U={():{}}
            for X in sorted(cells,key=int.bit_count,reverse=True):
                assert X!=S and (X&S)==X
                C=self.solve(X,new);W={}
                for p,options in U.items():
                    for y in C:
                        v=join(p,y);b=prepend(c,v)
                        if any(le(x,b)for x in front):continue
                        add(W,v,{**options,X:y})
                U=W
                if not U:break
            for k,j in U.items():add(front,prepend(c,k),(B,j))
        self.memo[S,cache]=front
        return front
    def tree(self,p,S=None,cache=EMPTY):
        m=self.m
        if S is None:S=m.all
        if m.stop(S):return dict(verdict=m.stop(S))
        B,N=self.solve(S,cache)[p]
        c,cp,H=m.step(S,B,cache)
        return dict(buy=[m.names[i]for i in B],fee=c,branches=[
            [ans,self.tree(N.get(mask,()),mask,cp)]for ans,mask in H.items()])
def summary(model,serial=False):
    start=perf_counter();d=DP(model,serial);Q=d.solve()
    out=dict(profiles=list(Q),prices=hull(Q) if Q else [],stat=dict(d.work),states=len(d.memo))
    out['policies']=[dict(tail=q,tree=d.tree(q))for q in Q]
    return out,round(perf_counter()-start,4)
def select(m,p,delay=0,batches=None):
    return min((z for z in p['policies']if batches==None or len(z['tail'])<=batches),
        key=lambda z:(price(z['tail'],delay),len(z['tail']),z['tail']))
def path(m,t,history):
    S=m.all;cache=EMPTY;paid=0
    for ans in history:
        if 'buy'not in t:raise ValueError('history after verdict')
        I=[m.names.index(a)for a in t['buy']]
        c,cache,G=m.step(S,I,cache);paid+=c
        if tuple(ans) not in G:return dict(status='conflict',paid=paid)
        S=G[tuple(ans)]
        t=next(v for k,v in t['branches']if tuple(k)==tuple(ans))
    if 'verdict'in t:assert m.stop(S)==t['verdict']
    return dict(paid=paid,low=(S&~m.high).bit_count(),high=(S&m.high).bit_count(),
                status=t.get('verdict','ask'),buy=t.get('buy',[]),fee=t.get('fee',0))
def main():
    if len(sys.argv)>1 and sys.argv[1]=='--next':
        _,_,file,delay,limit,hist=sys.argv
        m=compile_model(read(file));U,_=summary(m)
        L=F(delay);assert L>=0
        choice=select(m,U,L,int(limit) or None)
        z=path(m,choice['tree'],json.loads(hist))
        print(json.dumps(dict(z,tail=choice['tail'],total_worst=str(price(choice['tail'],L)))));return
    for name in ['Base','Shell']:
        m=compile_model(read(name+'37.json'));O={}
        for serial in (True,False):
            out,t=summary(m,serial);O['serial' if serial else 'batch']=out
            print(name,serial,out['profiles'],out['prices'],out['states'],out['stat'],t,flush=True)
        save(name+'Trees37.json',O)
if __name__=='__main__':main()
