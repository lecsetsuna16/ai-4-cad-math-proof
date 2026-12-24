"""Independent continuous cover lower verifier. Imports only R43 geometry audit."""
from pathlib import Path
import CheckContinuous43 as geo
import json,gzip
from itertools import product,combinations
from functools import cache
if not __debug__:raise RuntimeError
def read(f):
    s=Path(f).read_bytes()
    return json.loads(gzip.decompress(s)if f.endswith('.gz')else s)
A=[(i,j-i,k-j,11-k)for i in range(12) for j in range(i,12) for k in range(j,12)]
def code(a,q):
    return tuple((2*geo.M+x)*(1<<k)//(16*geo.M)for x,k in zip(a[0],q,strict=True))
def checkpair(row,w=None):
    g,b=row
    assert g[1]==b[1] and (w is None or g[1]==w)
    assert g[2:4]==[9,-1]and b[2:4]==[11,1]and 3968<=g[1]<4096
    geo.verify(g);geo.verify(b)
    return {j for j in A if code(g,j)==code(b,j)}
def upper(P,w=None):
    assert set.union(*(checkpair(t,w)for t in P))==set(A)
    return [len({tuple(x[i][0])for x in P})for i in [0,1]]
def old():
    D=read('R44-Cover-46.json');L=geo.data['library'];X=read('Pairs44.json')
    test=set(map(tuple,D['allocations']));assert len(test)==46 and test<=set(A)
    z=upper([[L[g],L[b]]for g,b in D['pairs']],4032);assert z==[38,31]
    S,T=[[i for i,y in enumerate(L)if y[1:4]==[4032,h,s]]for h,s in [(9,-1),(11,1)]]
    assert (len(S),len(T))==(553,267)
    for v in S+T:geo.verify(L[v])
    joins={tuple(max(i,j)for i,j in zip(x,y))for x,y in combinations(test,2)}
    assert len(joins)==626
    for J in joins:assert {code(L[i],J)for i in S}.isdisjoint(code(L[i],J)for i in T)
    for rows,I,O in zip(X['disjoint'],[S,T],[T,S]):
        used=set()
        for j in rows:
            assert tuple(j)in A
            could={code(L[i],j)for i in O}
            sep={i for i in I if code(L[i],j)in could}
            assert sep and not sep&used
            used|=sep
    print('old pair count 46, individual bounds',sum(map(len,X['disjoint'])),sum(z))
    print('new first pass',len(X['pairs']),upper(X['pairs'],4032))
    F=checkpair(X['outside'],4032)&test
    assert len(F)>=2
    print('one newly certified pair hits',len(F),'old packing tests')
def verify(name,w,budget,plan):
    E=read(name+'44.json.gz');lib=E['library']
    L,H=(w,w) if w else (3968,4096)
    assert E['depth']==11
    for v in lib:geo.verify(v)
    def walk(t,q,p):
        if type(t)==int:
            a,r,k,s,_=lib[t];l,u=geo.lohi(p)
            assert (tuple(a),r,k,s) in [(l,H,9,1),(u,L,11,-1)]
            return 1
        i,nxt=t;assert 0<=i<4 and len(p[i])<q[i]
        assert set(nxt)=={k for k in '01' if geo.possible(i,p[i]+k)}
        return sum(walk(b,q,p[:i]+(p[i]+a,)+p[i+1:])for a,b in nxt.items())
    Z=set();count=0
    for s,row in E['proof'].items():
        j=tuple(map(int,s.split(',')));assert len(j)==4 and min(j)>=0 and max(j)<=11
        Z.add(j);count+=walk(row,j,('',)*4)
    # Binary prefixes imply that every coordinatewise larger plan is also sufficient.
    possible=set();maximal=[];all4=list(product(range(12),repeat=4))
    for p in reversed(sorted(all4,key=sum)):
        if sum(p)<11 or any(a<=p[0]and b<=p[1]and c<=p[2]and d<=p[3]for a,b,c,d in Z):continue
        possible.add(p)
        if not any(p[:i]+(p[i]+1,)+p[i+1:]in possible for i in range(4)):
            maximal.append(p)
    cols=[]
    for a,b,c,d in maximal:
        v=sum(1<<j for j,(i,k,s,r)in enumerate(A)if i<=a and k<=b and s<=c and r<=d)
        if v:cols.append(v)
    # Certify the lower bound by branching on a remaining test, without choosing any real pair.
    choices=[tuple(v for v in cols if v>>i&1)for i in range(len(A))]
    pts=sorted(range(len(A)),key=lambda i:len(choices[i]))
    block=[0]*len(pts)
    for i in pts:
        for x in choices[i]:block[i]|=x
    @cache
    def impossible(U,k):
        if U==0:return False
        if k==0:return True
        I=U;cnt=0
        for j in pts:
            if I>>j&1:
                cnt+=1;I&=~block[j]
                if cnt>k:return True
        i=next(j for j in pts if U>>j&1)
        live={x&U for x in choices[i]}
        return all(impossible(U^v,k-1)for v in live if not any(v!=t and v&t==v for t in live))
    assert impossible((1<<len(A))-1,budget-1)
    P=read(plan+'44.json')
    sizes=upper(P,w)
    assert len(P)==budget
    print(name,'forced prefix profiles',len(Z),'proof leaves',count,'maximal profiles',len(cols),'verified pair count',budget,'distinct G/B',sizes,'lower states',impossible.cache_info().currsize)
if __name__=='__main__':
    old()
    verify('Envelope',None,11,'Shared')
    verify('Tight',4032,12,'New')
    verify('MinW',3968,11,'Shared')
