"""Second implementation, standard library only. No imports from planner or table compiler.
Checks all branch-budget refutations and upper routes, plus local AC refutations.
Bit masks are interpreted from their integer values; no strategy is consulted as an oracle."""
from itertools import product,combinations
from collections import Counter
from pathlib import Path
import json,hashlib,sys
if not __debug__:raise RuntimeError('Assertions required')
def load(n):return json.loads(Path(n+'38.json').read_text(encoding='utf8'))
def ids(p):
    while p:
        q=p&-p;yield q.bit_length()-1;p^=q
def world(n):
    if n in ('base','V1'):
        for k in range(64):
            i,r=divmod(k,16);u=list(map(int,format(r,'04b')))
            yield u[i],([int(j==i)for j in range(4)]+u+
                   [4+2*u[j] if j==i else 'U'for j in range(4)])
    elif n.startswith('maj'):
        d=int(n[3:])
        for r in range(1<<d):
            u=list(map(int,format(r,'0'+str(d)+'b')))
            x=sum(u[:4]);yield int((x>2 or x==2 and u[0]) ^ (sum(u[4:])%2)),u
    elif n in ('V4','V5'):
        t=6 if n=='V4'else 9
        for i in range(t+1):yield int(i==0),[int(i!=j)for j in range(1,t+1)]
    else:
        if n in ('bands','V2'):E=[(-1,-1,-1),(1,1,1)]
        if n in ('pure','V3'):E=[(-1,-1,-1),(0,0,0),(1,1,1)]
        if n=='low':E=[(0,0,0)]
        if n in ('mid','high'):
            E=sorted(set(tuple(s*t for t in v)for v in product([0,1],repeat=3)
                   for s in (-1,1) if n=='high'or not v[-1]))
        for j in range(64):
            a,b,x,y=j//32,j//16%2,j//4%4,j%4
            l=x if a==0 else y;h=x if b==int(n=='V2')else y
            for p,q,r in E:
                A=['U']*4;A[a]=2+2*l+p;A[2+b]=2*h+q
                yield int(l>1 or h>2),[1-a,1-b,*A,r,x>>1,x,y>>1,y,j]
def catalog(n):
    if n in ('base','V1'):
        return 'J1 J2 J3 J4 H1 H2 H3 H4 M1 M2 M3 M4'.split(),([1]*6+[3,3]+[2]*4 if n=='base'else [2,1,2,1,2,3,1,2,3,2,3,3])
    if n.startswith('maj'):
        k=int(n[3:]);return ['q'+str(j+1)for j in range(k)],[1]*k
    if n in ('V4','V5'):
        k=6 if n=='V4'else 9;return ['site'+str(j+1)for j in range(k)],[1]*k
    return 'J1 J3 M1 M2 M3 M4 R X1 X2 Y1 Y2 F'.split(),{
        'V2':[1,1,2,2,2,2,2,2,3,1,4,12],'V3':[1,1,1,3,3,1,4,1,2,1,3,12]
        }.get(n,[1,1,2,2,2,2,1,1,2,3,5,12])
class Judge:
    def __init__(self,n):
        self.name=n;self.keys,c=catalog(n)
        a=list(world(n));self.hi=sum(l<<j for j,(l,v) in enumerate(a))
        self.rows=[v for l,v in a];self.all=(1<<len(a))-1
        self.N=len(c)
        self.close=[1<<j for j in range(self.N)]
        price=c[:]
        for j,z in enumerate(self.keys):
            if z in ('X2','Y2'):
                assert all(u[j]//2==u[j-1]for u in self.rows)
                self.close[j]|=1<<(j-1);price[j]-=c[j-1]
        self.memo={};self.cost=[sum(price[j]for j in ids(mask))for mask in range(1<<len(c))]
        self.groups=[]
        for j in range(len(c)):
            g={}
            for i,r in enumerate(self.rows):g[r[j]]=g.get(r[j],0)+(1<<i)
            self.groups.append(g)
        self.sha=hashlib.sha256(json.dumps([(t,p,[u[j]for u in self.rows])for j,(t,p) in enumerate(zip(self.keys,c))]
                    +[[l for l,z in a]]).encode()).hexdigest()
    def mono(self,S):return S&self.hi in (0,S)
    def moves(self,S):return [j for j,g in enumerate(self.groups) if sum(bool(S&z)for z in g.values())>=2]
    def positive(self,r,B):
        def check(S,T,t):
            assert S
            if isinstance(t,str):
                assert self.mono(S) and t==('reject'if self.hi&S else'pass')
                return self.cost[T]
            a=t[0];j=self.keys.index(a)
            assert not T>>j&1
            H={k:S&p for k,p in self.groups[j].items()if S&p}
            assert len(H)==len(t[1]) and set(H)==set(dict(t[1]))
            return max(check(H[u],T|self.close[j],z) for u,z in t[1])
        assert check(self.all,0,r['tree'])<=B
        if 'portfolio'in r:
            P=[int(q,16)for q in r['portfolio']]
            assert len(P)==self.N
            for i in range(len(self.rows)):
                t=0
                for j,z in enumerate(P):
                    if z>>i&1:t|=self.close[j]
                assert self.cost[t]<=B
            # independent opening rule in REVERSE menu order
            def cut(S):
                if self.mono(S):return
                q=next((i for i in reversed(self.moves(S)) if S&P[i]==S),None)
                assert q is not None
                for g in self.groups[q].values():
                    if g&S:cut(g&S)
            cut(self.all)
    def negative(self,r,B):
        assert self.sha==r['digest'] and r['status']=='NO'and B==r['budget']
        seen=set()
        for h,T,L in r['proof']:
            S=int(h,16);assert S and not self.mono(S) and not S&~self.all
            assert self.cost[T]<=B
            Z=[q for q in self.moves(S) if self.cost[T|self.close[q]]<=B]
            assert sorted(q for q,a in L)==Z
            for q,y in L:
                child=S&self.groups[q][y]
                assert child and child!=S and (child,T|self.close[q])in seen
            seen.add((S,T))
        assert (self.all,0)in seen
    def local(self,r,maximal=False):
        # For every row requested by a proof, independently enumerate all
        # price-feasible subsets (including the ones giving redundant data).
        assert self.sha==r['digest']
        def leaves(x):
            if x not in out:
                z=self.rows[x];L=set()
                for T,c in enumerate(self.cost):
                    if c>r['price'] or any(self.close[j]&~T for j in ids(T)):continue
                    if maximal and any(h&~T and self.cost[T|h]<=r["price"] for h in self.close):continue
                    U=self.all
                    for j in ids(T):U&=self.groups[j][z[j]]
                    if self.mono(U):L.add((T,U))
                out[x]=L
            return out[x]
        out={};gone={}
        for T,x,d,y in r['drop']:
            z=self.rows[x];U=self.all
            for j in ids(T):U&=self.groups[j][z[j]]
            assert (T,U) in leaves(x) and (T,U)not in gone and not (U>>y)&1
            diff=sum(1<<j for j in ids(T)if z[j]!=self.rows[y][j])
            assert diff
            for l in leaves(y):
                if l[0]&diff:assert l in gone and gone[l]<d
            gone[T,U]=d
        assert leaves(r['reason' if maximal else 'row'])<=gone.keys()
        return len(out)
    def atlas(self,B):
        # Direct per-question-set grouping using answer tuples, no prefix tree.
        C=[]
        for t,c in enumerate(self.cost):
            if c>B or any(self.close[q]&~t for q in ids(t)):continue
            g={};ids0=list(ids(t))
            for i,w in enumerate(self.rows):
                k=tuple(w[j]for j in ids0);g[k]=g.get(k,0)|(1<<i)
            for U in g.values():
                if self.mono(U):C.append((t,U))
        return C
    def filter(self,B):
        C=self.atlas(B);sizes=[len(C)]
        while True:
            A=[0]*self.N;U=0
            for P,S in C:
                U|=S
                for q in ids(P):A[q]|=S
            if U!=self.all:return [],sizes,(U^self.all).bit_count()
            W=[]
            for P,S in C:
                x=self.rows[(S&-S).bit_length()-1]
                missed=self.all^S
                for q in ids(P):missed&=self.groups[q][x[q]] | ~A[q]
                if not missed:W.append((P,S))
            if len(W)==len(C):return W,sizes,0
            sizes.append(len(W));C=W
    def cutproof(self,r,L):
        # This independent checker conditions on rows with surviving domains,
        # then intersects per-row permitted sets directly (no charge bit sets).
        if r['why']=='no_leaf':assert not L;return 0
        assert r['method']=='ac'
        S=[int(h,16)for h in r['cuts']]
        assert all(x and not x&~self.all and not self.mono(x)for x in S)
        qs=[self.moves(x)for x in S]
        P=[set()for i in self.rows]
        for t,U in L:
            for i in ids(U):P[i].add(t)
        count=0
        def feasible(D,rest):
            nonlocal count
            count+=1
            if not rest:return True
            scores=[]
            ok=[]
            unions=[];must=[]
            for row in D:
                a,b=0,(1<<self.N)-1
                for T in row:a|=T;b&=T
                unions.append(a);must.append(b)
            for i in rest:
                valid=[];yes=False
                for q in qs[i]:
                    if all((unions[x]>>q)&1 for x in ids(S[i])):
                        if all((must[x]>>q)&1 for x in ids(S[i])):
                            yes=True;break
                        valid.append(q)
                if not yes:
                    if not valid:return False
                    ok.append(i);scores.append((len(valid),-S[i].bit_count(),i,valid))
            if not scores:return True
            _,_,i,V=min(scores)
            for q in V:
                W=D.copy()
                for x in ids(S[i]):W[x]={z for z in D[x]if z>>q&1}
                if feasible(W,[j for j in ok if j!=i]):return True
            return False
        assert not feasible(P,list(range(len(S))))
        return count

def main():
    demand=load('Demand');tiny=load('Local')
    main=load('Search');priced=load('Price');negative=load('Elimination');bench=load('Experiments')
    stats={}
    for n,p in main.items():
        d=Judge(n);v=p['V'];assert d.sha==p['upper']['digest']
        d.negative(p['lower'],v-1);d.positive(p['upper'],v)
        for z in priced[n].values():
            assert z['value']==v
            d.positive(z,v)
        V,steps,missing=d.filter(v-1)
        k=0;np=0
        if n in negative:k=d.local(negative[n])
        if demand[n]['status']=='NO':
            d.local(demand[n],True);d.local(tiny[n],True)
        for key,r in bench[n].items():
            method,b=key.split('@');b=int(b)
            if method=='ac'and b==v-1:assert r['steps']['sizes']==steps and missing==r['steps']['uncovered']
            if 'tree'in r:d.positive(r,b or v)
            if method=='cut-ac'and r['status']=='NO':np=d.cutproof(r,V)
            if r['status']=='NO':assert b<v
            if r['status']=='YES':assert b>=v
            if r['status']=='EXACT':assert r['value']==v
        stats[n]=dict(V=v,lower_dag_nodes=len(p['lower']['proof']),independent_leaf_counts=steps,
                      first_missing=missing,one_row_proof_support=k,cut_check_nodes=np)
        print('OK',n,v,steps,missing,'cuts search',np,flush=True)
    Path('Checks38.json').write_text(json.dumps(stats,indent=1,sort_keys=True),encoding='utf8')
if __name__=='__main__':main()
