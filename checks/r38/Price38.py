"""Post-pilot exact price-only AND/OR solver. No target price or saved strategy input."""
from Cuts38 import *
from time import perf_counter
import tracemalloc,gc,csv,sys
def forced(m):
    # Pack the complete answer word. Removing one digit must remove ALL
    # witnesses of an opposite label before the corresponding action can be skipped.
    code=[0]*len(m.worlds);blocks=[]
    for a,g in zip(m.actions,m.parts):
        w=max(1,(len(g)-1).bit_length());shift=sum(k for j,k in blocks)
        blocks.append((shift,w));ids={r:i for i,r in enumerate(g)}
        code=[c|(ids[r]<<shift) for c,r in zip(code,a.responses)]
    out=[]
    for j,(s,w) in enumerate(blocks):
        mask=~(((1<<w)-1)<<s);seen={};Z=0
        for i,c in enumerate(code):
            k=c&mask;seen[k]=seen.get(k,0)|(1<<i)
        for v in seen.values():
            if m.stop(v) is None:Z|=v
        out.append(Z)
    return out

class Pricer:
    def __init__(self,m,force=True):
        self.m=m;self.stats=Counter()
        self.essential=forced(m) if force else [0]*len(m.actions)
        self.exact={};self.fail={}
        self.upper=sum(a.cost for a in m.actions)
        self.parts=[list(g.values())for g in m.parts]
        self.bills={}
        for status in range(4):
            L=[]
            for q,a in enumerate(m.actions):
                z=status;c=a.cost
                if a.field>=0:
                    v=1<<a.field
                    if a.depth==1:z|=v
                    else:
                        if status&v:c-=m.prices[(a.field,1)]
                        z&=~v
                L.append((c,q,z))
            self.bills[status]=sorted(L)
    def price(self,S,h,b):
        key=(S,h)
        if key in self.exact:
            self.stats['reuse']+=1;return self.exact[key][0]
        if b<=self.fail.get(key,0):
            self.stats['cutoff']+=1;return b+1
        self.stats['expanded']+=1
        high=self.m.high
        options=[];forced_cost=0
        for c,j,h2 in self.bills[h]:
            if c>b:break
            self.stats['tested']+=1
            G=[u&S for u in self.parts[j] if u&S]
            if len(G)<2:continue
            # Every row whose mate differs only in this test forces it.
            need=self.essential[j]&S
            if need:forced_cost=max(forced_cost,c)
            U=[g for g in G if g&high and g&~high]
            if not U:
                options.append((0,0,c,j,h2,U))
                break
            U.sort(key=int.bit_count,reverse=True)
            if need==S:
                options=[(1,0,c,j,h2,U)];self.stats['forced']+=1;break
            options.append((1,c,j,j,h2,U))
        best=b+1;choice=None
        for _,__,___,j,h2,U in sorted(options):
            a=self.m.actions[j];c=a.cost
            if a.depth==2 and h&(1<<a.field):c-=self.m.prices[(a.field,1)]
            if c+bool(U)>=best:continue
            self.stats['actions']+=1
            z=0
            for g in U:
                z=max(z,self.price(g,h2,best-c-1))
                if z+c>=best:break
            if z+c<best:
                best=z+c;choice=(best,j,h2)
                if best<=forced_cost:break
        if choice is None:self.fail[key]=b
        else:self.exact[key]=choice
        return best
    def tree(self,S,h):
        if self.m.stop(S):return self.m.stop(S)
        v,q,t=self.exact[S,h]
        return [self.m.names[q],[[r,self.tree(g&S,t)]for r,g in self.m.parts[q].items()if g&S]]
    def solve(self):
        if self.m.stop(self.m.all):return dict(value=0,tree=self.m.stop(self.m.all))
        v=self.price(self.m.all,0,self.upper)
        if v>self.upper:return dict(status='impossible')
        T=self.tree(self.m.all,0);z,u=replay(self.m,T)
        assert z['worst']==v
        return dict(status='EXACT',tree=T,value=v,stats=dict(self.stats),stored=len(self.exact.keys()|self.fail.keys()))
def run():
    timed='--time'in sys.argv
    from Bench38 import experiment
    H=[];P={}
    for n in CASES:
        V=None;P[n]={}
        for method in ['R37','pure','forced']:
            def f():return experiment(n,0,'R37') if method=='R37'else Pricer(make(n),method=='forced').solve()
            if timed:gc.collect()
            t=perf_counter();o=f();u=perf_counter()-t
            if V is None:V=o['value']
            assert o['value']==V
            P[n][method]=o
            if timed:
                gc.collect();tracemalloc.start()
                assert o==f()
                peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
                z=o.get('stats',{})
                H.append([n,method,V,o.get('states',z.get('expanded')),o.get('attempts',z.get('actions')),z.get('tested',''),
                          z.get('forced',0),round(u*1000,4),round(peak/1024,2)])
        print(n,V,P[n]['forced']['stats'],flush=True)
    save('Price38.json',P)
    if timed:
        with open('Price38.csv','w',encoding='utf8',newline='')as file:
            W=csv.writer(file);W.writerow('name method value expanded actions inspected forced ms KiB'.split());W.writerows(H)
if __name__=='__main__':run()
