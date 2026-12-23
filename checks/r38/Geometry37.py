"""Compile a public registered patch family to jointly attainable readout classes.
No evaluation sources or cached solution are imported. Units mm and micrometres."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from dataclasses import dataclass
import json
if not __debug__:raise RuntimeError("assertions required")
def read(f):
    def unpack(x):
        if isinstance(x,list):return [unpack(t)for t in x]
        if isinstance(x,dict):return {k:unpack(v)for k,v in x.items()}
        if isinstance(x,str):
            try:return F(x)
            except ValueError:return x
        return x
    return unpack(json.loads(Path(f).read_text(encoding='utf8')))
def save(f,x):Path(f).write_text(json.dumps(x,default=str,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
@dataclass(frozen=True)
class Action:
    name:str
    cost:int
    responses:tuple
    field:int=-1
    depth:int=0
    bits:int=1
class Outside(ValueError):pass
@dataclass
class Model:
    actions:list
    worlds:list
    labels:tuple
    def __post_init__(self):
        self.names=[a.name for a in self.actions]
        assert len(set(self.names))==len(self.actions)
        self.parts=[]
        for a in self.actions:
            assert a.cost>0 and len(a.responses)==len(self.worlds)
            cells={}
            for i,r in enumerate(a.responses):cells[r]=cells.get(r,0)|(1<<i)
            self.parts.append(cells)
        self.high=sum(1<<i for i,v in enumerate(self.labels)if v)
        self.all=(1<<len(self.labels))-1
        self.prices={(a.field,a.depth):a.cost for a in self.actions if a.field>=0}
    def stop(self,S):
        if not S:return 'conflict'
        if S&self.high==0:return 'pass'
        if S&self.high==S:return 'reject'
        return None
    def credit(self,i,cache):
        a=self.actions[i]
        if a.field<0:return a.cost
        j=cache[a.field]
        return a.cost-self.prices.get((a.field,j),0) if j<a.depth else 0
    def bill(self,batch,cache):
        z=list(cache);cost=0
        for i in batch:
            a=self.actions[i]
            if a.field>=0:
                if cache[a.field]>=a.depth or z[a.field]!=cache[a.field]:raise ValueError("prefix overlap")
                z[a.field]=a.depth
            cost+=self.credit(i,cache)
        return cost,tuple(z)
    def step(self,S,batch,cache):
        price,new=self.bill(batch,cache)
        parts={():S}
        for i in batch:
            parts={k+(r,):m&mask for k,m in parts.items() for r,mask in self.parts[i].items() if m&mask}
        return price,new,parts

def regions(d):
    r,p,h=d['radius'],d['plateau'],d['support'];g=d['position']+d['clearance']
    assert 0<g<p<h and 2*h*h<r*r and r<F(1,4) and d['size_mm']==100 and d['tau']==5
    assert d['noise_um']>=0
    if d['model']=='paired':
        ell=d['side'];z=d['edge_shift']
        if not (0<z<d['position'] and ell+g<p and ell-g>z and r+z+r<F(1,4)
                and 2*(ell+g)**2<r*r and ell+g<F(1,4)):
            raise Outside('edge / safety proof outside template')
def original(d):
    regions(d);assert d['model']=='one_keep'
    def h(w):return (2+16*w)/(1+2*w)
    height=[];y=[];label=[]
    for l,r in d['weights']:
        assert F(0)<l<=r and (l>=d['comparison'] or r<d['comparison'])
        assert h(r)<=F('4.4') or h(l)>=F('5.6')
        a=round(h(l)-d['noise_um']);b=round(h(r)+d['noise_um'])
        if a!=b:raise Outside('nonconstant rounded height')
        y.append(a);height.append(int(l>=d['comparison']));label.append(int(h(l)>5))
    X=[(j,t) for j in range(4) for t in product(range(len(y)),repeat=4)]
    A=[]
    for f in 'JHM':
        for i in range(4):
            def reply(j,t):
                if f=='J':return int(i==j)
                if f=='H':return height[t[i]]
                return y[t[i]] if i==j else 'U'
            A.append(Action(f+str(1+i),d[f][i],tuple(reply(j,t)for j,t in X),bits=2 if f=='M' else 1))
    return Model(A,X,tuple(label[t[j]]for j,t in X))

def paired(d):
    regions(d);assert d['model']=='paired'
    I=range(4);D=d['radius_x'];e=d['noise_um']
    assert 0<D<F(1,8)
    assert all(0<p[0]<p[1] for p in d['prefix'])
    for a,b in d['calibration']:assert a<=b
    M={};L={}
    def report(l,r):
        i=round(l-e);j=round(r+e)
        if i!=j:raise Outside('one class would span multiple codes')
        return i
    for j in I:
        x=F(2*j+1,8)
        assert (4*(x-D))//1==(4*(x+D))//1==j
        for t in (0,1):
            f=5+8*(x-(F(3,4) if t else F(1,2)))
            assert abs(f)+8*D<=F('4.4') or abs(f)-8*D>=F('5.6')
            L[t,j]=int(abs(f)-8*D>5)
            for k,(a,b) in enumerate(d['calibration']):M[t,j,k]=report(f-8*D+a,f+8*D+b)
    ref=[report(*t) for t in d['calibration']]
    X=list(product(range(2),range(2),I,I,range(len(ref))))
    def idx(i):return (i%2)^int(i>=2 and d['cross'])
    def on(x,i):return x[i//2]==i%2
    def code(x,i):return x[2+idx(i)]
    def label(x):
        return int(any(L[i//2,code(x,i)]for i in I if on(x,i)))
    A=[]
    def add(n,c,f,bits=1,field=-1,j=0):
        if c is not None:A.append(Action(n,c,tuple(f(x)for x in X),field,j,bits))
    for i in I:
        add('J'+str(i+1),d['J'][i],lambda x:int(on(x,i)))
        add('M'+str(i+1),d['M'][i],lambda x:M[i//2,code(x,i),x[4]]if on(x,i)else 'U',3)
    for i in range(2):
        add('C'+str(i+3),d['centerJ'],lambda x:0)
        for j in (1,2):
            add(('X','Y')[i]+str(j),d['prefix'][i][j-1],lambda x:x[2+i]>>(2-j),j,i,j)
    add('R',d['ref'],lambda x:ref[x[4]],1)
    # Return trim choices plus two two-bit weight prefixes, not a label.
    add('F',d['fallback'],lambda x:((x[0]*2+x[1])*4+x[2])*4+x[3],6)
    return Model(A,X,tuple(label(x)for x in X))
def compile_model(d):return original(d)if d['model']=='one_keep'else paired(d)
if __name__=='__main__':
    for f in ['Base37.json','Shell37.json']:
        d=read(f);m=compile_model(d)
        print(f,len(m.worlds),m.high.bit_count(),[(a.name,len(p))for a,p in zip(m.actions,m.parts)])
