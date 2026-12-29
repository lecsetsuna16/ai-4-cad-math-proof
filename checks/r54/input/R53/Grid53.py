"""Infer a rectangular atlas from directed coedges. Face names are opaque."""
from Domain53 import *
from collections import defaultdict
from Topology53 import topology,curve,evalnet,V

def extract(g):
    topo=topology(g);ids={};link=defaultdict(list)
    for k,f in g['faces'].items():
        assert len(f['loops'])==1 and len(f['loops'][0])==4 and f['sense']==-1 and not f['periodic_u']
        R={}
        for u in f['loops'][0]:
            p=u['pc'];a,b=[curve(p,Q(t)) for t in [0,1]]
            q=[((0,0),(1,0)),((1,0),(1,1)),((0,1),(1,1)),((0,0),(0,1))].index((a,b))
            assert u['sign']==[-1,-1,1,1][q] and p['deg']==1 and curve(p,Q(1,2))==tuple((x+y)/2 for x,y in zip(a,b))
            e=u['edge'];C=g['edges'][e]['space'];L=V(C['breaks'])
            assert L==V(f['breaks'][q%2])
            for j,(l,r) in enumerate(zip(L,L[1:])):
                for t in range(C['deg']+f['deg'][q%2]+1):
                    h=Q(t,C['deg']+f['deg'][q%2])
                    sl=dict(C,H=C['H'][j*C['deg']:j*C['deg']+C['deg']+1])
                    assert evalnet(f,*curve(p,l+h*(r-l)))==curve(sl,h)
            assert q not in R;R[q]=e;link[e].append((k,q))
        ids[k]=R
    def move(k,q):
        L=link[ids[k][q]]
        return next(h for h,r in L if r==(q+2)%4)
    def orbit(k,q):
        L=[]
        while k not in L:L.append(k);k=move(k,q)
        assert k==L[0];return L
    M=[orbit(k,1) for k in orbit(min(ids),2)]
    assert len(set(sum(M,[])))==len(ids)==sum(map(len,M))
    for j,row in enumerate(M):assert [move(k,2) for k in row]==M[(j+1)%len(M)]
    topo['layout']=M
    return topo
class Grid(Atlas):
    def __init__(self,g,M):
        self.tall=len(M);self.wide=sum(len(g['faces'][k]['breaks'][0])-1 for k in M[0])
        self.grid={};self.G=[]
        for L in M:
            x=[]
            for k in L:
                a=g['faces'][k];p,q=a['deg'];s=p*(q+1)
                for i in range(len(a['breaks'][0])-1):x.append(Tensor(a['H'][i*s:i*s+(p+1)*(q+1)],p,q))
            assert len(x)==self.wide
            self.G.append(x)
        assert self.tall>=3 and self.wide>=3
        self.anchor=(Q(1,2),Q(1,2));self.sense=-1
        f=g['faces'][M[0][0]]
        self.point=evalnet(f,Q(f['breaks'][0][1])/2,Q(1,2))
    def evaluate(self,i,j,x,y):return *self.G[j][i].bound(x,y),True
    @lru_cache(10000)
    def enlarge(self,i,j,x,y,d):return self.evaluate(i,j,tuple(i0*S//d for i0 in x),tuple(j0*S//d for j0 in y))
    def box(self,c):
        if c not in self.grid:
            i,j,d=c;self.grid[c]=self.evaluate(i//d,j//d,unit(i%d,d),unit(j%d,d))
        return self.grid[c]
if __name__=='__main__':
    from Atlas53 import solve
    from Ray53 import seed
    g=json.loads((ROOT/'input/Fixture53.json').read_bytes());D=extract(g);print(D)
    A=Grid(g,D['layout']);t=perf_counter();r=solve(A,6)
    print('sec',perf_counter()-t,'outward',seed(A)['outward'])
