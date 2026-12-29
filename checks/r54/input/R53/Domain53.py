"""A translated rectangular atlas. Duct profile: two trimmed caps, two cyclic walls.
Topology, incidence, and native cap retiling must be verified separately.
No inverse spatial mapping, design equation or contact location is used."""
from Range53 import *
from collections import Counter
from time import perf_counter
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'input'/'R52'))
import Read52
def read(slot='orig'):
    if slot!='orig':return Read52.receive(ROOT/'input/R52/evidence',slot)
    g=json.loads((ROOT/'input/R52/evidence/Network52.json').read_bytes())
    return g,[g['faces'][k]['H'] for k in ('north','south')]
def unit(i,d):return (i*S//d,(i+1)*S//d)
def clip(a):return (max(0,a[0]),min(S,a[1]))
def at(P,u,w):
    X,D= P.bound(u)[:2]
    return X,D
class Atlas:
    def __init__(self,g,H):
        self.tall=4;self.wide=4
        self.grid={};self.nd=0
        self.p=[];self.c=[];self.ed=[];self.m=[]
        self.decoded='H' not in g['faces']['north']
        assert self.decoded==('H' not in g['faces']['south'])
        for i,name in enumerate(['north','south']):
            f=g['faces'][name];self.c.append(Tensor(H[i],*f['deg']))
            if not self.decoded:assert H[i]==f['H']
            else:
                E=g['edges']
                def edge(k):
                    p=E[k]['space']
                    return Tensor(p['H'],p['deg'])
                self.ed.append([[edge(s+name+str(j)) for j in range(4)] for s in ('inner','outer')])
            R=[]
            for L in f['loops'][::-1]:
                R.append({int(w['edge'][-1]):Tensor(w['pc']['H'],w['pc']['deg']) for w in L})
            self.p.append(R)
        for i,name in enumerate(['outer','inner']):
            f=g['faces'][name];p,q=f['deg'];L=(q+1)*p
            self.m.append([Tensor((f['H']*2)[j*L:j*L+L+q+1],p,q) for j in range(4)])
    @lru_cache(None)
    def ring(self,c,i,j,x):
        a=self.p[c][i][j].bound(x)
        return (tuple(map(clip,a[0])),a[1])
    @lru_cache(None)
    def shift(self,c,i,j,x):
        if not self.decoded:return ((zero,)*3,)*2
        # Only old edge controls, new surface controls and old pcurves are used.
        def residue(x):
            p,d=composite(self.c[c],*self.ring(c,i,j,x))
            a,b,_=self.ed[c][i][j].bound(x)
            return minus(p,a),minus(d,b)
        _,b=residue(x);m=(x[0]+x[1])//2
        w,_=residue((m,m))
        return plus(w,times(b,(x[0]-m,x[1]-m))),b
    def evaluate(self,j,row,x,v):
        if row%2==0:
            i=row//2;l=self.ring(i,0,j,x);o=self.ring(i,1,j,x)
            q,dx,dy=tile(v,l,o)
            val,U,V=self.c[i].bound(*map(clip,q))
            def apply(d):return plus(times(U,d[0]),times(V,d[1]))
            return (val,apply(dx),apply(dy),det(dx,dy)[1]<0)
        m=row//2
        W,U,V=self.m[m][j].bound(x,v)
        a,l=self.shift(1,1-m,j,x);b,h=self.shift(0,1-m,j,x)
        return plus(W,vMix(a,b,v)),plus(U,vMix(l,h,v)),plus(V,minus(b,a)),True
    @lru_cache(25000)
    def enlarge(self,i,j,x,y,d):
        X=tuple(v*S//d for v in x);Y=tuple(v*S//d for v in y)
        sg=j in (1,2)
        if sg:Y=sub(one,Y)
        W,U,V,ok=self.evaluate(i,j,X,Y)
        return (W,U,negv(V) if sg else V,ok)
    def box(self,c):
        if c in self.grid:return self.grid[c]
        x,y,d=c
        i,j=x//d,y//d
        X=unit(x%d,d);Y=unit(y%d,d);sg=j in (1,2)
        if sg:Y=sub(one,Y)
        # north goes inside to outside, outer wall high to low, south outside to inside, inner low to high
        W,U,V,ok=self.evaluate(i,j,X,Y)
        if sg:V=negv(V)
        self.grid[c]=(W,U,V,ok)
        return self.grid[c]
