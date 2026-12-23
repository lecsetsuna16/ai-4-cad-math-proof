"""Small exact univariate sign engine, Python stdlib. Ascending coefficient order.
Uses Sturm variation including repeated roots. Every isolated point has a cell.
Intervals are rational enclosures, not replacements for a root."""
from fractions import Fraction as Q
from functools import lru_cache
from math import gcd,lcm
from collections import defaultdict
if not __debug__:raise RuntimeError('assertions required')
def trim(a):
    v=list(a)
    while v and not v[-1]:v.pop()
    return tuple(v)
def add(*ps):return trim([sum(p[i] for p in ps if len(p)>i) for i in range(max(map(len,ps)))])
def scale(p,s):return trim([s*i for i in p])
def sub(p,q):return add(p,scale(q,-1))
def mul(p,q):
    if not p or not q:return ()
    v=[0]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q):v[i+j]+=x*y
    return trim(v)
def dx(p):return trim([v*i for i,v in enumerate(p) if i])
def evalq(p,x):
    z=Q()
    for i in reversed(p):z=z*x+i
    return z
def sign(p,x):
    # No division while evaluating integer polynomials at rationals.
    N=x.numerator;D=x.denominator;v=0;d=1
    for a in reversed(p):v=v*N+a*d;d*=D
    return (v>0)-(v<0)
@lru_cache(None)
def primitive(p):
    if not p:return ()
    d=lcm(*(x.denominator for x in p))
    a=[int(d*x)for x in p]
    n=gcd(*a) or 1
    return trim([x//n for x in a])
def division(p,q):
    p=list(p);v=[0]*max(0,len(p)-len(q)+1)
    while p and len(p)>=len(q):
        k=len(p)-len(q);t=Q(p[-1],q[-1]);v[k]=t
        for j,y in enumerate(q):p[k+j]-=t*y
        while p and not p[-1]:p.pop()
    return trim(v),tuple(p)
@lru_cache(None)
def pgcd(p,q):
    while q:p,q=q,primitive(division(p,q)[1])
    return p
@lru_cache(None)
def sturm(p):
    if len(p)<2:return (p,)
    g=pgcd(p,dx(p))
    if len(g)>1:p=primitive(division(p,g)[0])
    chain=[p,dx(p)]
    while True:
        rem=primitive(division(*chain[-2:])[1])
        if not rem:break
        chain.append(scale(rem,-1))
    return tuple(chain)
def changes(P,x):
    s=0;n=0
    for p in P:
        v=sign(p,x)
        if v:
            if v*s<0:n+=1
            s=v
    return n
def roots_open(p,l,h):
    if len(p)<2 or l>=h:return 0
    seq=sturm(p)
    return changes(seq,l)-changes(seq,h)-int(sign(seq[0],h)==0)
def roots_closed(p,l,h):
    if len(p)<2:return 0
    return roots_open(p,l,h)+int(sign(p,l)==0)+int(l<h and sign(p,h)==0)
@lru_cache(None)
def isolate(p,l,h,depth):
    if len(p)<2:return ()
    if len(p)==2:
        x=-Q(p[0],p[1]);return ((x,x),) if l<=x<=h else ()
    # Fast filter on [-1,1].
    if max(abs(l),abs(h))<=1 and abs(p[0])>sum(map(abs,p[1:])):return ()
    out=[]
    def split(a,b,count,r):
        if not count:return
        if count==1 and r<=0 and sign(p,a) and sign(p,b):
            out.append((a,b));return
        m=(a+b)/2
        mid=int(not sign(p,m));left=roots_open(p,a,m)
        split(a,m,left,r-1)
        if mid:out.append((m,m))
        split(m,b,count-left-mid,r-1)
    if not sign(p,l):out.append((l,l))
    split(l,h,roots_open(p,l,h),depth)
    if not sign(p,h):out.append((h,h))
    return tuple(out)
def arrange(polys,L,R):
    levels={p:16 for p in polys if len(p)>1}
    while True:
        roots=sorted((a,b,p)for p,depth in levels.items() for a,b in isolate(p,L,R,depth))
        groups=[];again=set()
        for a,b,p in roots:
            if not groups or groups[-1][1]<a:
                groups.append([a,b,[p]])
            else:
                l,r,ps=groups[-1]
                x=max(l,a);y=min(r,b)
                if not roots_closed(pgcd(ps[0],p),x,y):
                    again.add(p);again.update(ps)
                    continue
                groups[-1]=[x,y,ps+[p]]
        if not again:return groups,max(levels.values())
        for p in again:
            levels[p]*=2
            if levels[p]>2048:raise ArithmeticError('isolation undecided, do not certify')
def norm(p):
    x=primitive(p)
    return scale(x,-1) if x and x[-1]<0 else x
class Axis:
    def __init__(self,ps,marks):
        marks=sorted(set(map(Q,marks)))
        keys=set(map(norm,ps))|{norm((-v,1))for v in marks}
        self.nodes,self.depth=arrange(keys,marks[0],marks[-1])
        N=len(self.nodes)
        self.size=2*N-1;self.all=(1<<self.size)-1
        self.at={l:2*i for i,(l,h,_) in enumerate(self.nodes)if l==h}
        assert all(v in self.at for v in marks)
        self.vals={};where=defaultdict(list)
        for i,(_,_,grp) in enumerate(self.nodes):
            for p in grp:where[p].append(2*i)
        for p in keys:
            if not p:self.vals[p]=(0,self.all,0);continue
            i=0;z=hi=0
            for x in where[p]+[self.size]:
                if i<x:
                    v=self.sample(i)
                    if v is None:v=self.nodes[i//2][0]
                    # If i is a rational point, it is not a zero of this p.
                    t=sign(p,v)
                    if not t:
                        # An enclosure endpoint can coincide with another root.
                        v=self.sample(x-1)
                        if v is None:v=self.nodes[(x-1)//2][1]
                        t=sign(p,v)
                    assert t
                    if t>0:hi|=(1<<x)-(1<<i)
                if x<self.size:z|=1<<x
                i=x+1
            self.vals[p]=(self.all^(hi|z),z,hi)
    def masks(self,p):
        p=primitive(p)
        if not p:return 0,self.all,0
        return self.vals[p] if p[-1]>0 else self.vals[scale(p,-1)][::-1]
    def sample(self,i):
        if i%2==1:return (self.nodes[i//2][1]+self.nodes[i//2+1][0])/2
        l,h,_=self.nodes[i//2]
        return l if l==h else None
    def endpoint(self,i):
        a,b,p=self.nodes[i]
        if a==b:return str(a)
        return 'root('+','.join(map(str,min(p,key=lambda u:(len(u),u))))+' in '+str(a)+'..'+str(b)+')'
    def display(self,x):
        out=[]
        while x:
            i=(x&-x).bit_length()-1;k=x>>i
            j=i+(k^(k+1)).bit_length()-2
            out.append(('(' if i%2 else '[')+self.endpoint(i//2)+','+
                       self.endpoint((j+1)//2)+(')'if j%2 else ']'))
            x>>=j+1;x<<=j+1
        return out
if __name__=='__main__':
    f=(-1,0,2);g=mul(f,f);h=mul(g,(0,1));p=mul(h,(-1,1))
    z=Axis([p,(),f,g,h,(0,0,1)],[-1,0,1])
    assert z.size==9 and z.masks(g)[0]==0 and z.masks(g)[1].bit_count()==2
    assert z.masks(p)[1].bit_count()==4 and z.masks((0,0,1))[1]==1<<z.at[0]
    assert z.masks(())[1]==z.all and z.display(1<<z.at[0])==['[0,0]']
    # near, distinct rational/algebraic roots and common irrational roots
    a=mul(f,(0,1));b=mul(f,(-1,1))
    X=Axis([a,b,(-10000000001,0,20000000000)],[-1,0,1])
    assert X.size==13 and X.depth>=30
    print('PASS repeated, common, near and endpoint roots, identically zero row')
