"""Exact prefix design in the registered 4 x 4 single-message family.
State is an ordered tuple (depth,word) for h, w, r. No label or sample identity input."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
ROOT=((0,0),)*3
def peak(h,w,r):return 128*w/((w+r)*(24-h))
def box(s):
    return [(F(b)+F(j*t,1<<d),F(b)+F((j+1)*t,1<<d))for (b,t),(d,j)in zip([(0,8),(47,1),(15,1)],s)]
def children(x,i):
    d,j=x[i]
    return tuple(x[:i]+((d+1,2*j+b),)+x[i+1:]for b in (0,1))
def ends(x):
    (a,A),(b,B),(c,C)=box(x)
    return peak(a,b,C),peak(A,B,c)
def flags(x,n):
    # gamma=1/n. Both extrema are open because the upper w/r endpoints are excluded.
    (i,u),(j,v),(k,t)=x
    D=1<<i;w=((47<<j)+v)<<k;r=((15<<k)+t)<<j
    return (16*w*D*n<(w+r+(1<<j))*(3*D-u)*(5*n-1),
            16*(w+(1<<k))*D*n>(w+r+(1<<k))*(3*D-u-1)*(5*n+1))
def pair(s,n):
    (a,A),(b,B),(c,C)=box(s)
    for p in range(1,90):
        m=F(1,2**p)
        x=(a,b/63,(C-m*(C-c))/63);y=(A-m*(A-a),(B-m*(B-b))/63,c/63)
        if peak(*x)<=5-F(1,n) and peak(*y)>=5+F(1,n):return x,y
    raise AssertionError()
def plans(n):
    for i in range(n+1):
        for j in range(n+1-i):yield i,j,n-i-j
def first(n,z):
    # Test only the highest h-cell that still admits a good source.
    i,j,k=z
    for v,t in product(range(1<<j),range(1<<k)):
        D=1<<i;w=((47<<j)+v)<<k;r=((15<<k)+t)<<j
        u=min(D-1,3*D-1-(16*w*D*n)//((w+r+(1<<j))*(5*n-1)))
        s=((i,u),(j,v),(k,t))
        if u>=0 and all(flags(s,n)):return s
    return None
def fixed(n):
    for d in range(30):
        L=[z for z in plans(d)if first(n,z) is None]
        if L:
            return d,L,[pair(first(n,z),n) for z in plans(d-1)]
def width(d):
    i,j,k=d
    # largest height cell is worst by monotonicity of the derivative
    I=(i,(1<<i)-1)
    def loss(v,t):
        a,b=ends((I,(j,v),(k,t)));return b-a
    return max(loss(v,t)for v,t in product(range(1<<j),range(1<<k)))
def accuracy(n):
    # eliminate bad plans even on the (0,0) lower weight corner
    for d in range(30):
        R=[]
        for i,j,k in plans(d):
            a,b=ends(((i,(1<<i)-1),(j,0),(k,0)))
            if (b-a)*n<=2:
                W=width((i,j,k))
                if W*n<=2:R.append(((i,j,k),W))
        if R:return d,R
def tree(n,cost):
    @lru_cache(None)
    def win(s,d):
        f=flags(s,n)
        if not all(f):return 'pass' if f[0] else 'fail' if f[1] else 'excluded'
        if d<=0:return False
        for i in range(3):
            if all(win(a,d-1)for a in children(s,i)):return i+1
        return False
    for d in range(cost+1):
        if win(ROOT,d):break
    assert win(ROOT,d)
    def dump(s,b):
        j=win(s,b)
        return [j-1]+[dump(a,b-1)for a in children(s,j-1)]if type(j)==int else j
    # share identical states in the lower tree
    states={}
    def compact(s,b):
        if (s,b)not in states:
            assert not win(s,b)
            if not b:r=pair(s,n)
            else:
                r=[]
                for i in range(3):
                    k,a=next((k,a)for k,a in enumerate(children(s,i))if not win(a,b-1))
                    r.append([k,compact(a,b-1)])
            states[s,b]=(len(states),r)
        return states[s,b][0]
    root=compact(ROOT,d-1);assert root==len(states)-1
    return d,dump(ROOT,d),[r for j,r in sorted(states.values())],win.cache_info().currsize
def run():
    L=[]
    for n in [10,20,40,100]:
        D,A,C=fixed(n);print(n,'fixed',D,A,flush=True)
        B,P,R,count=tree(n,D)
        U,W=accuracy(n)
        print(n,'tree',B,len(R),count,'accuracy',U,W,flush=True)
        L.append(dict(n=n,depth=D,plans=A,conflicts=C,adaptive=B,tree=P,lower=R,errorDepth=U,errorPlans=W))
    def strip(t):return None if isinstance(t,str)else [t[0],strip(t[1]),strip(t[2])]
    Path('Protocol46.json').write_text(json.dumps({str(r['n']):strip(r['tree'])for r in L},separators=(',',':'))+'\n')
    import gzip
    Path('Bits46.json.gz').write_bytes(gzip.compress(json.dumps(L,default=str,separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':run()
