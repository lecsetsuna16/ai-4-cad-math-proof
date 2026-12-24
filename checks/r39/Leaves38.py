"""Packed leaf-domain consistency and capacity witnesses. All masks use public row order."""
from Table38 import *
from collections import Counter
class Atlas:
    def __init__(self,m,B,maximal=False):
        self.m=m;self.B=B;self.all=m.all;self.leaves=[];self.sets=0
        self.pred,self.p,self.diff=expand(m)
        self.split=0;self.terminal=0
        def grow(idx,price,T,G):
            self.sets+=1
            if not maximal or all(price+scalar_cost(self.p,k&~T)>B for k in self.pred if k&~T):
                for s in G:
                    if not s&m.high or not s&~m.high:
                        self.leaves.append((T,s,(s&-s).bit_length()-1))
            for j in range(idx,len(m.actions)):
                a=m.actions[j]
                if T&self.pred[j] or price+a.cost>B:continue
                H=[]
                for k in m.parts[j].values():H.extend(u&k for u in G if u&k)
                self.split+=len(H)
                grow(j+1,price+a.cost,T|self.pred[j],H)
        grow(0,0,0,[m.all])
        self.terminal=len(self.leaves)
        self.di=[tuple(d[v]for v in a.responses)for d,a in zip(self.diff,m.actions)]
        self.qs={T:tuple(bitids(T)) for T,_,_ in self.leaves}
    def afford(self,leaf):
        able=[0]*len(self.p);covered=0
        for t,g,_ in leaf:
            covered|=g
            for q in self.qs[t]:able[q]|=g
        return covered,able
    def prune(self,res=None,mode='ac',trace=False):
        if res is None:res=self.leaves
        n=[len(res)];log={};work=0
        while True:
            cover,able=self.afford(res)
            if cover!=self.all:
                return [],dict(sizes=n,uncovered=(self.all^cover).bit_count(),work=work),log
            new=[]
            for T,g,i in res:
                work+=1
                if mode=='ac':
                    hit=g
                    for q in self.qs[T]:hit|=able[q]&self.di[q][i]
                    if hit!=self.all:
                        if trace:
                            z=self.all^hit
                            log[T,g]=(len(n),(z&-z).bit_length()-1)
                        continue
                elif mode=='route':
                    # Peel feasible common-prefix tests along this particular leaf.
                    S=self.all
                    while S!=g:
                        old=S
                        for q in self.qs[T]:
                            if not S&~able[q]:S&=~self.di[q][i]
                        if old==S:break
                    if S!=g:continue
                else:raise ValueError(mode)
                new.append((T,g,i))
            if len(new)==len(res):
                return new,dict(sizes=n,uncovered=0,work=work,roots=[
                   self.m.names[j] for j,x in enumerate(able)if x==self.all and len(self.m.parts[j])>1]),log
            n.append(len(new));res=new
    def cert(self):
        final,r,L=self.prune(trace=True)
        assert not final
        by=[[]for _ in self.m.worlds]
        for T,g,j in self.leaves:
            for i in bitids(g):by[i].append((T,g))
        x=min((i for i,c in enumerate(by)if all(k in L for k in c)),key=lambda i:len(by[i]))
        mark={};Z=[]
        def kill(k):
            if k in mark:return
            n,y=L[k];t,u=k
            j=(u&-u).bit_length()-1
            diff=sum(1<<q for q in self.qs[t] if (self.di[q][j]>>y)&1)
            assert diff
            for b in by[y]:
                if b[0]&diff:
                    assert L[b][0]<n
                    kill(b)
            mark[k]=len(Z);Z.append([t,j,n,y])
        for k in by[x]:kill(k)
        return dict(price=self.B,row=x,drop=Z,digest=digest(self.m),count=len(self.leaves),prune=r)
    def roots(self,res):
        _,A=self.afford(res)
        return [self.m.names[j]for j,g in enumerate(A)if g==self.all and len(self.m.parts[j])>1 and
           self.prune([v for v in res if v[0]>>j&1])[0]]
def pairs(t):
    _,able=t.afford(t.leaves);m=t.m
    U=[0]*len(m.worlds);w=0
    for T,g,i in t.leaves:
        for j in bitids(g):U[j]|=g
    for x,Z in enumerate(U):
        if not Z:return dict(status='NO',row=x)
        D=m.all^Z
        for q,a in enumerate(able):
            if a>>x&1:D&=~(t.di[q][x]&a)
        w+=D.bit_count()
    return dict(status='NO'if w else'OPEN',blocked=w//2)
def main():
    R={};W={}
    for name,b in zip(CASES,[3,5,4,7,7,5,3,4,5,6]):
        m=make(name)
        for B in (b,b+1):
            t=Atlas(m,B);C,D,_=t.prune()
            A=t.roots(C);rt=t.prune(mode='route')[1]
            z=dict(pairs=pairs(t),ac=D,route=rt,root=A,paid_sets=t.sets)
            print(name,B,z['pairs'],D['sizes'],D['uncovered'],A,'route',rt['sizes'],rt['uncovered'])
            R[name+'-'+str(B)]=z
            if not C:
                W[name]=t.cert()
                print('compressed',len(W[name]['drop']))
    save('Elimination38.json',W);save('Leaves38.json',R)
if __name__=='__main__':main()
