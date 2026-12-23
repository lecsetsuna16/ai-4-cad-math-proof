"""Independent checker. No imports of model compiler, planner, or optimizer.
Reconstruct the response universe, replay upper trees, and REFUTE every
strict improvement with budget-constrained adversarial recursion."""
from fractions import Fraction as Q
from itertools import product,combinations
from functools import lru_cache
from pathlib import Path
from collections import Counter
import json,math,time
if not __debug__:raise RuntimeError("Assertions required")
def read(name):return json.loads(Path(name).read_text(encoding="utf8"))
def size(k):return k.bit_count()
def universe(kind,d):
    if kind in ('orig','tariff'):
        for x in range(16):
            b=[(x>>i)&1 for i in range(4)]
            for h in range(4):
                r={}
                for i in range(4):
                    s=str(i+1);r['H'+s]=b[i];r['J'+s]=int(h==i)
                    r['M'+s]=(4+2*b[i] if i==h else 'U')
                yield b[h],r
    else:
        # Residual alphabets are proven below by inequalities on the
        # common error, with the same weight for repeated weight index.
        if kind=='bands':values=[(1,1,1),(-1,-1,-1)]
        if kind=='small':values=[(0,0,0)]
        if kind in ('medium','large'):
            values=sorted(set((sign*p,sign*q,sign*z)for sign in [-1,1]for p,q,z in product([0,1],repeat=3)
                           if kind=='large' or z==0))
        for a,b,x,y in product([0,1],[0,1],range(4),range(4)):
            for r,t,q in values:
                z={'J1':1-a,'J2':a,'J3':1-b,'J4':b,'X1':x//2,'X2':x,'Y1':y//2,'Y2':y,
                   'C3':0,'C4':0,'R':q,'F':32*a+16*b+4*x+y}
                z.update({'M'+str(i):'U'for i in range(1,5)})
                f=(x,y)[a];g=(x,y)[b]
                z['M'+str(1+a)]=2+2*f+r
                z['M'+str(3+b)]=2*g+t
                yield int(f>=2 or g==3),z
def fees(d):
    C={name+str(i+1):p for name in ('J','M','H')if name in d for i,p in enumerate(d[name]) if p}
    if 'prefix'in d:
        C.update({'R':d['ref'],'C3':d['centerJ'],'C4':d['centerJ'],'F':d['fallback']})
        for j,name in enumerate(('X','Y')):
            C[name+'1'],C[name+'2']=d['prefix'][j]
    return C
def direct_cost(C,Qry,paid):
    c=0;q=set(paid)
    for j in Qry:
        assert j not in paid
        if j[0]in 'XY' and j.endswith('2'):
            one=j[0]+'1';assert one not in Qry
            if one in paid:c-=C[one]
            q.add(one)
        c+=C[j];q.add(j)
    return c,frozenset(q)

# The economic state contains the paid prefix only. Other already-read
# tests are constant on this branch, so are not repurchased.
def test(kind,d,record,serial=False):
    tic=time.perf_counter()
    C=fees(d);W=list(universe(kind,d));n=len(W)
    high=sum(int(h)<<i for i,(h,_)in enumerate(W));allworlds=(1<<n)-1
    key=lambda x:x and x&high and x&~high
    part={}
    for j in C:
        A={}
        for i,(_,t)in enumerate(W):A[t[j]]=A.get(t[j],0)|(1<<i)
        part[j]=A
    def audit_tree(state,node,paid,fee=0,steps=0):
        if 'verdict'in node:
            assert state and not key(state)
            assert node['verdict']==('reject'if state&high else 'pass')
            return {(fee,steps)}
        B=node['buy'];assert B and (len(B)==1 or not serial)
        assert len(B)==len(set(B))
        c,u=direct_cost(C,B,paid);assert c==node['fee']
        cells={tuple(r):v for r,v in node['branches']}
        assert len(cells)==len(node['branches'])
        used=0;path=set()
        for rs,nextnode in cells.items():
            S=state
            for j,r in zip(B,rs,strict=True):S&=part[j][r]
            assert S and not(S&used);used|=S
            path|=audit_tree(S,nextnode,u,fee+c,steps+1)
        assert used==state
        return path
    sizes=[]
    for entry in record['policies']:
        path=audit_tree(allworlds,entry['tree'],frozenset())
        tail=tuple(max(c for c,r in path if r>=p)for p in range(1,max(y for x,y in path)+1))
        assert list(tail)==entry['tail']
        sizes.append(tail)
    assert set(sizes)==set(map(tuple,record['profiles']))
    def permitted(S,paid):
        return [j for j in C if j not in paid and sum(bool(S&v)for v in part[j].values())>1]
    @lru_cache(None)
    def subsets(S,paid,bound):
        if bound<1:return ()
        T=permitted(S,paid);out=[]
        # No merging of answer partitions between different first batches.
        for i in range(1,1+min(1 if serial else bound,len(T))):
            for B in combinations(T,i):
                if any(x+'1'in B and x+'2'in B for x in ('X','Y')):continue
                c,u=direct_cost(C,B,paid)
                if c>bound:continue
                A=[S]
                for j in B:
                    A=[x&v for x in A for v in part[j].values() if key(x&v)]
                cache=frozenset(w for w in u if w[0]in 'XY')
                out.append((c,cache,tuple(sorted(A,key=size,reverse=True))))
        return sorted(out,key=lambda z:(len(z[2]),z[0]))
    @lru_cache(None)
    def wins(S,paid,bounds):
        if not key(S):return True
        if not bounds or bounds[0]<=0:return False
        for c,u,A in subsets(S,paid,bounds[0]):
            if not A:return True
            if len(bounds)==1 or c>=bounds[1]:continue
            new=tuple(x-c for i,x in enumerate(bounds[1:],1)if x>=c+i)
            if all(wins(y,u,new) for y in A):return True
        return False
    # Exact lower bounds at zero fee for each limit on number of batches.
    budgets={}
    cap=min((x[0] for x in sizes if len(x)==1),default=sum(C.values()))
    for r in range(1,cap+1):
        b=min((x[0]for x in sizes if len(x)<=r),default=cap+1)
        budgets[r]=b if b<=cap else None
        assert not wins(allworlds,frozenset(),(b-1,)*min(r,b-1))
    # If a tree were strictly cheaper anywhere, its path fees must be
    # below the proposed piecewise envelope. Enumerate attainable integer
    # ceilings by intersections with every possible path price line.
    segments=record['prices'];start=Q(0);vectors=set()
    for a,b,F,G,T in segments:
        a=Q(a);assert a==start
        b=Q(b)if b!=None else None
        assert tuple(T)in sizes
        points={a}
        if b!=None:points.add(b)
        for x in range(1,cap+1):
            for j in range(1,x+1):
                if G==j:continue
                u=Q(x-F,G-j)
                if u>a and (b==None or u<b):points.add(u)
        knots=sorted(points)
        if b==None:knots+=[knots[-1]+2]
        checks=knots+[(l+r)/2 for l,r in zip(knots,knots[1:])]
        for u in checks:
            V=F+u*G
            assert min(max(fee+u*j for j,fee in enumerate(v,1)) for v in sizes)==V
            assert max(fee+u*j for j,fee in enumerate(T,1))==V
            z=tuple(min(cap,math.ceil(V-u*j)-1) for j in range(1,cap+1) if math.ceil(V-u*j)-1>=j)
            vectors.add(z)
        start=b
    assert start is None
    def le(v,w):return len(w)>=len(v) and all(a<=b for a,b in zip(v,w))
    checks=sorted(v for v in vectors if not any(w!=v and le(v,w)for w in vectors))
    for v in checks:assert not wins(allworlds,frozenset(),v),(kind,v)
    print('PASS',kind,serial,n,'optimal',sizes,'strict-improvement tests',checks,'states',wins.cache_info().currsize,round(time.perf_counter()-tic,3),flush=True)
    return dict(classes=n,serial=serial,tail=sizes,at_most=budgets,hardest=checks,all_limits=len(vectors),states=wins.cache_info().currsize)
def main():
    base=read('Base37.json');d=read('Shell37.json');p=read('Pricing37.json');D=read('Drift37.json')
    out={}
    for k,z,T in [('orig',base,read('BaseTrees37.json')),('tariff',p['config'],{'batch':p['results']}),
            ('bands',d,read('ShellTrees37.json')),('small',d,D['41/100']),('medium',d,D['9/20']),('large',d,D['1'])]:
        out[k]={a:test(k,z,r,a=='serial')for a,r in T.items()if a in ('serial','batch')}
    Path('Proof37.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':main()
