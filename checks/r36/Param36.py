"""Linear slices in one or two real unknowns. Polynomial dependence on s.
Sign masks hold exact feasibility across ALL open cells and knots."""
from Root36 import *
from itertools import product,combinations
from collections import Counter,defaultdict
from pathlib import Path
import json,math
def save(name,v):Path(name).write_text(json.dumps(v,indent=1,default=str,ensure_ascii=False)+'\n',encoding='utf8')
def read(path):
    def conv(x):
        if isinstance(x,dict):return {k:conv(v)for k,v in x.items()}
        if isinstance(x,list):return tuple(map(conv,x))
        if type(x)==int:return Q(x)
        if type(x)==str:
            try:return Q(x)
            except ValueError:return x
        return x
    return conv(json.loads(Path(path).read_text(encoding='utf8')))
def row(v,b,op=False):
    t=[trim(u)for u in (*v,b)]
    D=math.lcm(*(x.denominator for u in t for x in u))
    P=[tuple(int(D*x)for x in u)for u in t]
    c=math.gcd(*(x for u in P for x in u)) or 1
    return tuple(tuple(x//c for x in u)for u in P[:-1]),tuple(x//c for x in P[-1]),bool(op)
def rational(rows):
    if not rows:return ()
    n=len(rows[0][0])
    def solve(C,d):
        if not d:return [] if all(b>0 or b==0 and not st for _,b,st in C) else None
        L=[];H=[];rest=[]
        for v,b,op in C:
            if not v[-1]:rest.append((v[:-1],b,op));continue
            (L if v[-1]<0 else H).append((tuple(-t/v[-1] for t in v[:-1]),b/v[-1],op))
        for (a,b,c),(x,y,z) in product(L,H):
            rest.append((tuple(i-j for i,j in zip(a,x)),y-b,c or z))
        M=solve(rest,d-1)
        if M is None:return None
        def vals(A):return [b+sum(i*j for i,j in zip(v,M))for v,b,_ in A]
        l=max(vals(L),default=None);h=min(vals(H),default=None)
        t=(l+h)/2 if l!=None and h!=None else l+1 if l!=None else h-1 if h!=None else Q(0)
        x=M+[t]
        for v,b,op in C:
            z=sum(i*j for i,j in zip(x,v));assert z<b or z==b and not op
        return x
    return solve(rows,n)
def specialize(data,s):
    return [(tuple(evalq(x,s)for x in v),evalq(b,s),op)for v,b,op in data]
def det(a,b):return sub(mul(a[0],b[1]),mul(a[1],b[0]))
@lru_cache(None)
def certificates(rows):
    """A failing certificate needs every polynomial in zeros to vanish,
    all cofactors in values strictly one sign, and the signed RHS to fail."""
    A,B,S=zip(*rows);D=len(A[0]);n=len(A)
    assert D in (1,2)
    if n==1:return [(tuple(A[0]),((1,),),B[0],S[0])]
    if n==2:
        v,w=A;z=(det(v,w),)if D==2 else ()
        candidates=[(z,(w[i],scale(v[i],-1)))for i in range(D)]
    elif n==3 and D==2:
        v,w,u=A;candidates=[((),(det(w,u),det(u,v),det(v,w)))]
    else:return []
    out=[]
    for z,m in candidates:
        if not all(m) or any(len(p)==1 for p in z):continue
        out.append((z,m,add(*(mul(x,y)for x,y in zip(m,B))),any(S)))
    return out
def fail(axis,clause):
    eq,M,b,strict=clause
    z=axis.all
    for x in eq:z&=axis.masks(x)[1]
    pos=neg=z
    for x in M:
        l,m,r=axis.masks(x);neg&=l;pos&=r
    l,m,r=axis.masks(b)
    return (pos&l)|(neg&r)|((pos|neg)&m if strict else 0)
def make_band(c,A,D,lower,upper,k,e):
    """Physical value (c + A.t)/(1 + D.t) times gain in [lower,upper].
    e in units of one bin. Caller proves denominator and true gain set."""
    assert upper>=lower>0
    x=k-Q(1,2)-e;y=k+Q(1,2)+e
    l=min(x/lower,x/upper);u=max(y/lower,y/upper)
    return (row([sub(a,(u*d,))for a,d in zip(A,D)],sub((u,),c),k%2),
            row([sub((l*d,),a)for a,d in zip(A,D)],sub(c,(l,)),k%2))
def symbols(K):return ','.join(str(z) for z in K)
@lru_cache(None)
def hull(p,l,h):
    # Exact Bernstein enclosure on [l,h].
    n=len(p)-1
    if n<0:return 0,0
    if n==0:return p[0],p[0]
    if l==-1 and h==1:
        # Map from [-1,1] to [0,1] using integers scaled by n!
        q=[sum(p[j]*math.comb(j,i)*(-1)**(j-i) for j in range(i,n+1))*2**i for i in range(n+1)]
        v=[sum(q[i]*math.comb(k,i)*(math.factorial(n)//math.comb(n,i)) for i in range(k+1)) for k in range(n+1)]
        return min(v),max(v)
    return -1,1 # no pruning elsewhere
def ignore(t,L,R):
    z,M,b,st=t
    for p in z:
        l,h=hull(p,L,R)
        if l>0 or h<0:return True
    J=[hull(p,L,R) for p in M];l,h=hull(b,L,R)
    plus=all(v>0 for u,v in J) and (l<0 or st and l<=0)
    minus=all(u<0 for u,v in J) and (h>0 or st and h>=0)
    return not (plus or minus)
class Solver:
    def __init__(self,P,B,L=-1,R=1,g=Q(3,5),marks=(),prune=False):
        self.P=P;self.B=B
        self.low=-g;self.high=g
        assert L< -g<g<R
        D=len(P[0][0]);self.d=D
        items=[(None,r)for r in P]+[((i,k),r)for i,b in enumerate(B)for k,z in b.items() for r in z]
        buckets=defaultdict(list);polys=set();count=0
        for n in range(1,D+2):
            for C in combinations(items,n):
                keys=tuple(sorted({x for x,r in C if x!=None}))
                if len(keys)!=len(set(i for i,k in keys)):continue
                count+=1
                for t in certificates(tuple(r for x,r in C)):
                    if prune and ignore(t,L,R):continue
                    buckets[keys].append(t)
                    a,v,w,s=t
                    polys.update(norm(q)for q in (*a,*v,w)if q)
        Y=Axis(polys,[L,R,-g,g,*marks]);self.Y=Y
        masks={};probes=0
        for keys,clauses in buckets.items():
            bad=0
            for t in clauses:bad|=fail(Y,t);probes+=1
            if bad:masks[keys]=bad
        self.m=masks;self.full=Y.all&~masks.get((),0)
        self.left=(1<<(Y.at[-g]+1))-1;self.right=Y.all^( (1<<Y.at[g])-1)
        self.anchors=(1<<Y.at[-g],1<<Y.at[g])
        self.info=dict(supports=count,clauses=probes,polynomials=len(polys),max_degree=max(map(len,polys),default=1)-1,
            event_points=len(Y.nodes),cells=Y.size,depth=Y.depth,nonzero_masks=len(masks))
        self.comb=defaultdict(list)
        for a in masks:
            if a:self.comb[tuple(i for i,k in a)].append(a)
    def get(self,indices,K):
        J=tuple(sorted(zip(indices,K)))
        V=self.full
        for n in range(1,min(self.d+1,len(J))+1):
            for S in combinations(J,n):V&=~self.m.get(S,0)
        return V
    def flat(self,indices):
        return {k:self.get(indices,k) for k in product(*(self.B[j] for j in indices))}
    def search(self,indices,cover=False):
        """Use masks involving the last new answer only.
        Stop a prefix when it can no longer contain both mandatory labels."""
        stats=Counter();H=[];decision={}
        def visit(prefix,V):
            stats['visited']+=1
            if not (V&self.left and V&self.right):
                stats['stopped']+=1
                label='pass' if V&self.left else 'reject' if V&self.right else 'incompatible'
                if cover:decision[symbols(prefix)]=label
                return
            if len(prefix)==len(indices):
                H.append((prefix,V));return
            j=indices[len(prefix)]
            earlier=list(zip(indices,prefix))
            for k in self.B[j]:
                x=V
                for h in range(min(len(prefix),self.d)+1):
                    for z in combinations(earlier,h):
                        stats['lookups']+=1
                        x&=~self.m.get(tuple(sorted((*z,(j,k)))),0)
                        if not x:break
                    if not x:break
                visit(prefix+(k,),x)
        visit((),self.full)
        return stats,H,decision
    def witness(self,ids,k,V):
        out=[]
        for S in [self.left,self.right]:
            q=V&S;assert q
            choices=[self.Y.sample(i)for i in range(self.Y.size)if q>>i&1]
            p=next((x for x in choices if x!=None),None)
            if p is None:
                out.append(dict(algebraic_only=self.Y.display(q)));continue
            rows=self.P+sum((list(self.B[j][m]) for j,m in zip(ids,k)),[])
            t=rational(specialize(rows,p));assert t!=None
            out.append(dict(s=p,t=t))
        return out
    def report(self,ids,details=False):
        obj=self.flat(ids)
        full=[(k,v)for k,v in obj.items()if v&self.left and v&self.right]
        ends=[k for k,v in obj.items()if all(v&x for x in self.anchors)]
        stats,H,tree=self.search(ids,True)
        assert H==full
        out=dict(ids=ids,universe=len(obj),reachable=sum(bool(v)for v in obj.values()),
                 endpoint_common=ends,common=[k for k,v in full],adaptive_steps=dict(stats),
                 flat_lookups=len(obj)*sum(math.comb(len(ids),j) for j in range(1,min(len(ids),self.d+1)+1)),
                 flat_cells=len(obj)*self.Y.size,
                 broken=sum(len(self.Y.display(v))>1 for v in obj.values()))
        if full:
            k,v=full[0];out['pair']=dict(k=k,real=self.witness(ids,k,v),source=self.Y.display(v))
        if details:
            out['intervals']={symbols(k):self.Y.display(v) for k,v in obj.items() if v}
            out['decisions']=tree
        return out
