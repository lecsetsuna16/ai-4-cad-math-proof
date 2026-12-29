"""Packet-only terminal decision on trimmed patches. No generator, witness, or private data in decide()."""
import json
from fractions import Fraction as Q
from pathlib import Path
import struct
from itertools import product
from functools import lru_cache
root=Path(__file__).resolve().parent
read=lambda f:json.loads((root/f).read_bytes())
DATA=read('fan.json')
S=DATA['S']
I=[(i,j,4-i-j) for i in range(5) for j in range(5-i)]
holes=((Q(7,16),Q(7,16)),(Q(11,16),Q(9,16)))
def delta(p,q):return (p[0]-q[0])**2+(p[1]-q[1])**2-Q(1,32)**2
def inside(p):return all(delta(p,q)>=0 for q in holes)
def half(a,b):return tuple((x+y)/2 for x,y in zip(a,b))
def leaves(T,r,Y):
    if 'proof' in r:
        yield T,{i:sum(Q(w)*Y[m] for m,w in a) for i,a in zip(I,r['proof'])}
    else:
        i,j=r['cut'];M=half(T[i],T[j])
        for k,v in zip((i,j),r['children']):
            V=list(T);V[k]=M
            yield from leaves(V,v,Y)
def next4(T,A):
    pts=[*T,half(T[0],T[1]),half(T[1],T[2]),half(T[2],T[0])]
    @lru_cache(None)
    def value(keys):
        if max(keys)<3:return A[tuple(keys.count(i) for i in range(3))]
        j=keys[-1]-3
        return (value(tuple(sorted(keys[:-1]+(j,))))+value(tuple(sorted(keys[:-1]+((j+1)%3,)))))/2
    for k in ((0,3,5),(3,1,4),(5,4,2),(3,4,5)):
        yield [pts[m] for m in k],{r:value(tuple(sorted(a for a,n in zip(k,r) for _ in range(n)))) for r in I}
def decide(packet,limit=18):
    assert len(packet)==40
    words=struct.unpack('>20H',packet)
    assert max(words)<=44000
    Y={i:Q(78000+w,20000) for i,w in zip(S,words)}
    queue=[]
    for z,g in zip([Q(0),Q(1)],DATA['G']):
        for t,c in leaves([(z,z),(1-z,z),(z,1-z)],g,Y):queue.append((t,c,0))
    nodes=0;level=0;open_=False
    while queue:
        T,P,h=queue.pop();nodes+=1;level=max(level,h)
        if max(P.values())<5:continue
        if any(all(delta(t,q)<0 for t in T) for q in holes):continue
        for t,r in zip(T,[(4,0,0),(0,4,0),(0,0,4)]):
            if inside(t) and P[r]>5:return 'reject',nodes,level,t
        if h>=limit:
            open_=True;continue
        for W,Z in next4(T,P):queue.append((W,Z,h+1))
    return 'open' if open_ else 'pass',nodes,level,None
def play():
    import Verify60 as V
    hist=Q(99999,20000);eps=Q(1,10)
    examples=[]
    for j in [None]+read('lower.json')['cuts']:
        if j is None:network=[hist-eps]*9
        else:
            i,k,n,z=j
            X=V.blossom([(Q(i,n),Q(k,n))]*4,2,2)
            value=V.dot(X,z)
            m=max(q for q in (abs(V.dot(x,z)) for x in V.D) if q<value)
            network=[hist+eps*Q(u,m) for u in z]
        words=[]
        for r in S:
            x=V.dot(network,V.D[r])
            w=99999 if abs(x-hist)<=eps else round(x*20000)
            assert abs(x-Q(w,20000))<=eps
            words.append(w-78000)
        packet=struct.pack('>20H',*words)
        state=decide(packet)
        assert state[0]==('pass' if j is None else 'reject')
        if j:
            t=state[3]
            assert inside(t) and V.dot(V.blossom([t]*4,2,2),network)>5-eps
        examples.append(dict(control=network,wire=packet.hex(),action=state))
    print('20-row wires',len(examples),'max nodes/depth',max(z['action'][1] for z in examples),max(z['action'][2] for z in examples))
    return json.dumps(examples,default=str,separators=(',',':'))
if __name__=='__main__':(root/'packets.json').write_text(play(),encoding='ascii')
