"""Budget loading on demand. Do not generate a table of terminal cells.
Keep row masks for the maximal sets; cache each cell's case only when inspected."""
from Leaves38 import *
def maximal(m,B):
    pred,c=grid(m)
    # DFS joins high prefixes without visiting non-closed masks.
    def walk(T,j,rem):
        if all(h&~T==0 or scalar_cost(c,h&~T)>rem for h in pred):
            yield T;return
        for i in range(j,len(c)):
            if pred[i]&T or m.actions[i].cost>rem:continue
            yield from walk(T|pred[i],i+1,rem-m.actions[i].cost)
    return list(walk(0,0,B))
def sparse(m,B):
    A=maximal(m,B);allx=m.all
    glob=m.high;init=Counter(max_sets=len(A))
    cells=[tuple(p.values()) for p in m.parts]
    index={T:sorted(bitids(T),key=lambda j:-len(cells[j]))for T in A}
    # Only split mixed groups. A pure parent makes all its children pure.
    # Store eligible rows, never a list of pure outcomes.
    D={}
    for T in A:
        H=[allx]
        for j in index[T]:
            H=[v for y in H for a in cells[j] if (v:=y&a)&glob and v&~glob]
            init['mixed_images']+=len(H)
            if not H:break
        D[T]=allx^sum(H)
    log=[];d=0
    def publish(found,x=None):
        return dict(status='NO' if found else 'OPEN',price=B,stats=dict(init),
         rounds=d,reason=x,drop=log,digest=digest(m))
    while True:
        d+=1;U=[0]*len(cells);G=[allx]
        # Bit-parallel bucket sort by the number of surviving portfolios.
        for T,W in D.items():
            if not W:continue
            for j in index[T]:U[j]|=W
            G.append(0)
            for j in reversed(range(len(G)-1)):
                a=G[j]&W;G[j]^=a;G[j+1]|=a
        if G[0]:return publish(True,(G[0]&-G[0]).bit_length()-1)
        mark=len(log)
        for H in G:
            if not H:continue
            while H:
                x=H&-H;i=x.bit_length()-1;other=False
                for T in A:
                    if not x&D[T]:continue
                    init['row_checks']+=1
                    linked=allx;g=allx
                    for j in index[T]:
                        a=m.parts[j][m.actions[j].responses[i]]
                        g&=a;linked&=(~U[j]|a)
                        if not linked&~g and linked==x:break
                    dead=linked&~g
                    if not dead:other=True;continue
                    y=(dead&-dead).bit_length()-1
                    log.append([T,i,d,y])
                    D[T]&=~g
                if not other:return publish(True,i)
                H-=x
        if mark==len(log):return publish(False)
def main():
    d={}
    for n,p in json.load(open('Search38.json')).items():
        v=p['V'];m=make(n);r=sparse(m,v-1)
        assert r['status']=='OPEN' or r['reason']!=None
        print(n,v-1,r['status'],len(r['drop']),r['stats'])
        d[n]=r
    save('Demand38.json',d)
if __name__=='__main__':main()
