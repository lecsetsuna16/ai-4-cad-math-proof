"""Exact minimax on the declared field menu. No edge coordinates used as labels."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
# Slots correspond to alpha_S,alpha_N (1 bit) and prefix t_S,t_N.
def box(s):
    w=Q(1,1<<len(s));a=int(s or '0',2)*w
    return a,a+w
def labels(h,closed):
    i,j,s,t=h;a,b=box(s);c,d=box(t)
    lo=max(a-d,c-b);hi=max(b-c,d-a)
    same=not i or not j or i==j
    diff=not i or not j or i!=j
    good=lo<Q(1,8) or (closed and lo==Q(1,8))
    bad=hi>Q(1,4) or (closed and hi==Q(1,4))
    return (int(same and good)+2*int((diff and good) or bad))
def child(h,i,x):
    return h[:i]+(h[i]+str(x),)+h[i+1:]
root=('','','','')
def legal(h):
    return [i for i in range(4) if i>1 or not h[i]]
def optimize(closed=False):
    @lru_cache(None)
    def win(h,r):
        if labels(h,closed)!=3:return -1
        if not r:return -2
        for i in legal(h):
            if all(win(child(h,i,x),r-1)!=-2 for x in (0,1)):return i
        return -2
    n=0
    while win(root,n)==-2:
        n+=1
        assert n<=12
    @lru_cache(None)
    def reduced(s,t,r):
        h=('0','0',s,t)
        if labels(h,closed)!=3:return True
        if r==0:return False
        return all(reduced(s+i,t,r-1) for i in '01') or all(reduced(s,t+i,r-1) for i in '01')
    k=next(q for q in range(n+1) if reduced('','',q))
    trace=[]
    def walk(h,r):
        i=win(h,r)
        if i==-1:
            trace.append(dict(history=h,label=labels(h,closed)));return str(4+labels(h,closed))
        assert i>=0
        return str(i)+''.join(walk(child(h,i,x),r-1) for x in (0,1))
    plan=walk(root,n)
    def prefix(t,i):return format(t,'0%db'%i) if i else ''
    def works(b,c):
        for i,j in product(range(1<<b),range(1<<c)):
            a=prefix(i,b);d=prefix(j,c)
            if labels(('0','0',a,d),closed)==3:return False
        return True
    fixed=[]
    for depth in range(1,12):
        fixed=[(i,depth-i) for i in range(depth+1) if works(i,depth-i)]
        if fixed:break
    return dict(closed=closed,depth=n,curvature_only=k,fixed_min=depth+2,tail_slots=fixed,
                tree=plan,leaf_count=len(trace),states=win.cache_info().currsize)
def simulate(T,world):
    s,n,a,b=world
    history=root;trace=[]
    while T[0] in '0123':
        i=int(T[0])
        x=[s,n][i] if i<2 else int([a,b][i-2]*(2<<len(history[i])))%2
        history=child(history,i,x)
        trace.append([i,x])
        def skip(j):return j+1 if T[j] in '456' else skip(skip(j+1))
        T=T[1 if not x else skip(1):]
    y=int(T[0])-4
    assert y==labels(history,False) and y!=0
    return trace,y
def example():
    a=optimize(False);b=optimize(True)
    paths=[]
    for z in [(1,0,Q(7,16),Q(9,16)),(1,1,Q(7,16),Q(9,16)),(0,0,Q(3,8),Q(5,8)),(0,0,Q(0),Q(1,8))]:
        t,label=simulate(a['tree'],z)
        paths.append(dict(fields=z,trace=t,label=label))
    return dict(halfopen=a,closed_overlap=b,replays=paths)
if __name__=='__main__':
    print(example())
