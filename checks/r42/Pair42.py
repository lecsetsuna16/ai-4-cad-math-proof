"""Synthetic fixed counterexamples and budgeted pair ranking. Exact rational comparisons."""
from fractions import Fraction as F
from itertools import combinations,product
from functools import lru_cache
from pathlib import Path
import time,json
if not __debug__:raise RuntimeError
def designs():
    # Entries in hundredths of a micrometre. Deterministic row permutations.
    for k in range(4):
        for j in range(12):
            r=1+j%4
            if k==0:danger=[(510,58+r,5), (510,-58-r,-5)]
            if k==1:danger=[(508,84,6),(508,-14,-1)]
            if k==2:danger=[(505,38,0),(505,0,38),(505,-38,-38)]
            if k==3:danger=[(510,52,0),(508,18,0)]
            baseline=449 if j<3 else 498
            rest=[(baseline-i%2,0,1+int(i%3==0))for i in range(16-len(danger))]
            A=rest+danger
            N=[A[(i*(2*r+1)+3*j)%16]for i in range(16)]
            assert all(300<=b-abs(x)-abs(y)<=500 and b+abs(x)+abs(y)<=600 for b,x,y in N)
            yield k,j,N
def length(x):return sum(map(abs,x[1:]))
def one(x):return x[0]-length(x)
def combine(x,y,p):
    a,b,c=[t+p*(s-t)for s,t in zip(x,y)]
    return a-abs(b)-abs(c)
def exact(x,y):
    L={F(0),F(1)}
    for a,b in zip(x[1:],y[1:]):
        if a*b<0:L.add(F(b,b-a))
    return max((combine(x,y,v),v)for v in L)
def propose(rows,method):
    G=list(combinations(range(16),2))
    def key(ij):
        x,y=[rows[i]for i in ij]
        if method=='solo':return -min(one(x),one(y)),-max(one(x),one(y)),ij
        p=F(1,2) if method=='equal'else F(length(y),length(x)+length(y))
        return -combine(x,y,p),ij
    return sorted(G,key=key)[:6]
def run():
    rows=[];T=[0]*3;M=['solo','equal','length']
    for k,j,S in designs():
        out=[]
        for i,method in enumerate(M):
            t=time.perf_counter()
            G=propose(S,method)
            high=max((exact(S[a],S[b]),a,b)for a,b in G)
            T[i]+=time.perf_counter()-t
            out.append([G,high])
        oracle=max((exact(A,B),i,l)for (i,A),(l,B)in combinations(enumerate(S),2))
        assert (oracle[0][0]>500)==(k<2)
        if k==2:
            assert tuple(sum(t) for t in zip(*(u for u in S if u[0]==505)))==(1515,0,0)
        if k==3:assert max(x-a for x,a,b in S)<=500 and max(x for x,a,b in S)>500
        rows.append(dict(family=k,test=j,visible=S,best=oracle,selected=out))
    for i,m in enumerate(M):
        print(m,'signed', [sum(t['selected'][i][1][0][0]>500 for t in rows if t['family']==k)for k in range(4)],
            '48 x 120 rankings, 6 exact checks per case;',round(T[i],4),'s')
    Path('Pairs42.json').write_text(json.dumps(rows,default=str,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
