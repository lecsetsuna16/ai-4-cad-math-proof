"""Pair tree discovery. Receives only the chart interface."""
from Domain53 import *
def spanpath(a,b,d,n):
    delta=wrap(a,b,n*d)
    if abs(delta)<=1:return None
    a0=(a//d)*d;u=a+delta;b0=(u//d)*d
    if abs(b0-a0)>d:return False
    # Move each rectangle toward a connecting cross-section in the common lift.
    v=max(a0,b0) if a0!=b0 else (a+u+1)//2
    return ((min(a,v)-a0,max(a+1,v)-a0),(min(u,v)-b0,max(u+1,v)-b0))
def bridge(A,c,e):
    x,y,d=c;u,v,_=e
    rx=spanpath(x,u,d,A.wide);ry=spanpath(y,v,d,A.tall)
    if rx==False or ry==False:return
    def obj(f,j):
        a,b,d=f
        return A.enlarge(a//d,b//d,rx[j] if rx else (a%d,a%d+1),ry[j] if ry else (b%d,b%d+1),d)
    t=glue(obj(c,0),obj(e,1),wrap(x,u,A.wide*d),wrap(y,v,A.tall*d))
    return t

def openbox(P,Q):
    return any(a<=y-1 or b<=x-1 for (x,a),(y,b) in zip(P,Q))
def split(c):
    x,y,d=c
    return [(2*x+i,2*y+j,2*d) for i in [0,1] for j in [0,1]]
def wrap(x,y,n):return (y-x+n//2)%n-n//2
def support(h,L):
    return sum(t*(a if t>=0 else b) for t,(a,b) in zip(h,L))
def halfspace(L):
    # A floating proposal is NEVER a certificate.
    a=[0.,0.,0.];cent=[]
    for v in L:
        V=[float(l+h) for l,h in v]
        n=sum(x*x for x in V)**.5
        if not n:return
        cent.append([x/n for x in V]);a=[x+y/n for x,y in zip(a,V)]
    for t in range(12):
        h=tuple(round(x*100000) for x in a)
        p=min(support(h,v) for v in L)
        if p>0:return h
        if t==0 and any(all(l<=0<=r for l,r in v) for v in L):return
        v=min(L,key=lambda u:support(h,u))
        z=[float(l if i>=0 else r) for i,(l,r) in zip(h,v)]
        n=sum(x*x for x in z)**.5
        if not n:return
        a=[x+y/n for x,y in zip(a,z)]
def constraints(L,R,dx,dy):
    for sx,sy in product((1,-1) if dx==0 else (dx,),(1,-1) if dy==0 else (dy,)):
        if not dx and not dy and sx<0:continue
        yield tuple((negv(V) if sg<0 else V) for sg,i in [(sx,1),(sy,2)] for V in ([L[i],R[i]] if L is not R else [L[i]]))
def glue(L,R,dx,dy):
    if not (L[3] and R[3]):return
    tests=[]
    for a in constraints(L,R,dx,dy):
        h=halfspace(a)
        if not h:return
        tests.append(h)
    return tests
def solve(atlas,depth=6,extend=True):
    A=atlas;nodes=Counter();miss=[];proof=[];word=[];levels=Counter()
    def go(c,e):
        x,y,d=c;u,v,_=e
        L=A.box(c);R=A.box(e)
        if openbox(L[0],R[0]):
            word.append('s');nodes['sep']+=1;return
        dx=wrap(x,u,A.wide*d);dy=wrap(y,v,A.tall*d)
        if abs(dx)<=1 and abs(dy)<=1:
            h=glue(L,R,dx,dy)
            if h:
                nodes['self' if c==e else 'corner' if dx*dy else 'edge']+=1
                proof.append(h);word.append('g');return
        elif extend and d>=4 and max(abs(dx),abs(dy))<=8:
            h=bridge(A,c,e)
            if h:
                nodes['bridge']+=1;proof.append(h);word.append('b');return
        if d>=1<<depth:
            word.append('?');nodes['miss']+=1;miss.append((c,e));return
        word.append('.');nodes['split']+=1;levels[d]+=1
        for l in split(c):
            for m in split(e):
                if c!=e or l<=m:go(l,m)
    roots=[(i,j,1) for i in range(A.wide) for j in range(A.tall)]
    for j,c in enumerate(roots):
        for e in roots[j:]:go(c,e)
    print('cover',depth,len(word),len(A.grid),nodes,levels,'first',miss[:1],flush=True)
    return dict(limit=depth,counts=dict(nodes),cells=len(A.grid),sequence=''.join(word),directions=proof,unknown=miss)
if __name__=='__main__':
    t=perf_counter()
    a=Atlas(*read(sys.argv[1]))
    print('built',perf_counter()-t)
    h=solve(a,int(sys.argv[2]))
    print('seconds',perf_counter()-t)
    print(Counter((x//d,y//d,u//d,v//d) for (x,y,d),(u,v,_) in h['unknown']).most_common(8))
