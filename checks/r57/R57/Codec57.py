"""Visible part: exactly one family of 16 independent nonnegative heights.
The entire policy knows degrees, domain, field index order, coefficient range and the threshold only."""
from Curve54 import *
import json
from pathlib import Path
root=Path(__file__).resolve().parent
L=json.loads((root/'map.json').read_bytes())
def D():
    R=[]
    for i in range(7):
        for j in range(7-i):
            def c(n,k):return comb(n,k) if 0<=k<=n else 0
            R.append([Q(c(3,a)*c(3,b)*c(3-a,j-b)*c(3-b,i-a),comb(6,i)*comb(6-i,j)) for a,b in product(range(4),repeat=2)])
    return R+[a[::-1] for a in R]
def transfer(h):
    W=[sum(x*y for x,y in zip(h,r)) for r in D()]
    return [W[i] for i in L['selection']]
def undo(P):
    Z=dict(zip(L['selection'],P))
    return [sum(Q(x)*Z[i] for i,x in r) for r in L['decoder']]
def encode(V,b):
    z=0
    for x in V:
        assert 0<=x<8
        z=(z<<b)+int(x*2**b/8)
    return z.to_bytes(32,'big')
def read(wire,mode):
    b,n=(16,16) if mode=='mother' else (12,21)
    z=int.from_bytes(wire,'big')
    assert len(wire)==32 and z<1<<(b*n)
    centers=[Q((((z>>(i*b))%(2**b))*2+1)*4,2**b) for i in reversed(range(n))]
    return (centers,Q(4,2**b)) if n==16 else (undo(centers),Q(4,2**b)*Q(L['old_opt']))
def bounds(P):
    H=[P[4*i:4*i+4] for i in range(4)]
    # Fixed uniform partition (thirds) for all cases; no coordinates inferred from secrets.
    V=[(Q(i,3),Q(i+1,3)) for i in range(3)]
    M=[];lo=[]
    for (l,r),(t,w) in product(V,repeat=2):
        X=[restrict(k,t,w) for k in H]
        Y=[restrict(k,l,r) for k in zip(*X)]
        M.extend(max(k) for k in Y)
        lo.extend(Y[i][j] for i,j in product((0,3),repeat=2))
    return max(lo),max(M)
def classify(wire,mode):
    X,eps=read(wire,mode);a,b=bounds(X)
    return ('pass' if b+eps<=5 else 'reject' if a-eps>5 else 'open'),a-eps,b+eps
def tasks():
    for offset in [Q(j,10000) for j in [-300,-100,-50,-10,-2,0,2,10,50,100,300]]:
        c=5-Q(32,81)+offset
        H=[c+2*(i==6) for i in range(16)]
        yield dict(x=H,mother=encode(H,16).hex(),triangle=encode(transfer(H),12).hex())
if __name__=='__main__':
    (root/'examples.json').write_text(json.dumps(list(tasks()),default=str,separators=(',',':')),encoding='ascii')
