"""Exact selection proof and frozen arithmetic. No LP solver needed."""
from fractions import Fraction as F
import sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
bank=root/'input'/'R52';ev=bank/'evidence'
sys.path.insert(0,str(bank))
from Inverse52 import tables,one,solve
def load(n):return json.loads((ev/(n+'52.json')).read_bytes())
def pack(s):return json.dumps(s,default=str,separators=(',',':'),sort_keys=True).encode()
N,S,T,A=tables(7,5)
def prepare():
    D=load('Decoder');d=load('Inverse')[1]
    sel=json.loads((root/'input/List53.json').read_bytes());C=sel['choice'];P=[i for i,q in d['decoder']]
    M=[A[i] for i in P];opt=F(d['opt'])
    assert len(C)==len({tuple(A[i]) for i in C})==96 and set(P)<=set(C)
    # Direct substitution of every discarded reading via the 48 square pivot rows.
    inverse=list(map(list,zip(*M)))
    lost={i:solve(inverse,A[i]) for i in set(range(len(A)))-set(C)}
    calc=[]
    for n,row in enumerate(D['full']):
        z=[F(0)]*182
        for i,v in row:
            if i in lost:
                for j,t in zip(P,lost[i]):z[j]+=t*F(v)
            else:z[i]+=F(v)
        assert sum(map(abs,z))<=opt
        for j,col in enumerate(zip(*A)):
            assert sum(a*b for a,b in zip(z,col) if a and b)==N*int(j==n)
        calc.append([(j,z[i]) for j,i in enumerate(C) if z[i]])
    assert max(sum(abs(x) for j,x in r) for r in calc)==opt
    X=list(map(F,d['dual']))
    assert max(abs(sum(t*s for t,s in zip(X,A[i]))) for i in C)==N and max(X)==opt
    bad=[];gap=[]
    for i,k,v in sel['forced']:
        R=max(abs(sum(a*b for a,b in zip(v,r))) for r in A if r!=A[i])
        assert v[k]*N>opt*R and R>0
        bad.append(tuple(A[i]));gap.append(F(v[k]*N,R))
    assert len(set(bad))==60 and set(bad)<={tuple(A[j]) for j in C}
    counts={}
    for p,q in [(3,3),(7,5),(10,10)]:
        L=tables(p,q)[3];counts[str((p,q))]=[len(L),len(set(map(tuple,L)))]
    return dict(indices=C,decoder=calc,counts=counts,forced=len(bad),min_exclusion=min(gap),opt=opt)
def plan(mode,d):
    M=load('Decoder')
    if mode=='mother':return [None]*48,None
    if mode=='half':return M['indices'],M['single']
    if mode=='both':return list(range(182)),M['full']
    if mode=='pick':return d['indices'],d['decoder']
    if mode=='merge':
        L=list(dict.fromkeys(tuple(v) for v in A))
        return [A.index(list(v)) for v in L],[[(L.index(tuple(A[i])),v) for i,v in r] for r in M['full']]
    raise ValueError()
def encode(mode,n,d):
    I,_=plan(mode,d);t=0
    B=load('Network')['faces']
    for name in ('north','south'):
        H=[tuple(map(F,v)) for v in B[name]['H']]
        for k,i in enumerate(I):
            m=H[k] if i==None else [sum(a*b for a,b in zip(A[i],col))/N for col in zip(*H)]
            for y in m:
                z=round(y*(1<<n));assert -(1<<(n+6))<=z<(1<<(n+6))
                t=(t<<(n+7))+(z%(1<<(n+7)))
    return t.to_bytes(len(I)*(n+7),'big')
def decode(mode,n,d,data):
    I,map0=plan(mode,d);size=n+7
    assert len(data)==len(I)*size
    t=int.from_bytes(data,'big')
    def pop():
        nonlocal t
        y=t%(1<<size);t>>=size
        return F(y-(1<<size) if y>=1<<(size-1) else y,1<<n)
    H=[]
    for _ in range(2):
        v=[pop() for _ in range(4*len(I))][::-1]
        r=[tuple(v[j:j+4]) for j in range(0,len(v),4)]
        if map0:r=[tuple(F(round(sum(F(a)*r[i][j] for i,a in row)*(1<<40)),1<<40) for j in range(4)) for row in map0]
        assert all(x[3]>0 for x in r)
        H.append(r)
    return H[::-1]
def scan(d):
    g=load('Network');H=[[tuple(map(F,x)) for x in g['faces'][k]['H']] for k in ['north','south']]
    R={}
    for mode,n in [('mother',16),('half',16),('half',24),('both',16),('merge',16),('pick',16),('pick',22),('pick',24)]:
        wire=encode(mode,n,d)
        h=decode(mode,n,d,wire)
        K=max(abs(p-q) for i,j in zip(H,h) for a,b in zip(i,j) for p,q in zip(a,b))
        if mode=='half' and n==16:assert wire==(ev/'Wire52-09.bin').read_bytes()
        if mode=='both':prev=h
        if mode=='merge':assert h==prev
        key=mode+str(n)
        r=F(1,2<<40)+F(1,2<<n)*F(dict(mother=1,half=301887).get(mode,d['opt']))
        assert K<=r
        E=5*r/(1-r) if r<1 else None
        L=sum((2*i*5*r+16*r+E*i*(19+2*r))/(1-r) for i in [7,5]) if E else None
        R[key]=dict(payload=len(wire),R=r,observed=K,E=E,L=L)
        print(key,len(wire),float(K),float(E*1000) if E else None)
    return R
if __name__=='__main__':
    d=prepare();print(d['counts'],d['forced'],float(d['min_exclusion']),len(pack(d)));scan(d)
