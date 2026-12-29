"""Exact directional witnesses on overlapping collars, including vertices and wraparound."""
from Shell52 import F,radii,polar,width
from Shell51 import recover
from itertools import product
from functools import lru_cache
from math import lcm,gcd
W=F(1,32)
def vect(j,r,i,k,s,t):
    x,y=polar(j,s,F(1));a=t*W
    R=r+i*a
    def push(u,v,w,X,Y):
        l=w+Y*v
        return l,v,-u+X*l/2
    U=push(i*x,i*y,k*i*R, k*width(R)+R*R*y*y/2,R*y)
    V=push(F(0),F(0),F(k),k*(width(r)-a)+r*r*y*y/2,r*y)
    E=push(-2*r*y/(1+s*s),2*r*x/(1+s*s),F(0),k*width(r)+r*r*y*y/2,r*y)
    return U,V,E
def block(j,r,i,k,kind):
    # Return homogeneous directional numerators and their positive denominators.
    n,m,p=[(8,3,4),(4,1,2),(10,0,5)][kind]
    rows=[]
    for h in range(n+1):
        s=F(h,n);w=(1+s*s)**p
        rows.append(recover([tuple(w*c for c in vect(j,r,i,k,s,F(l,max(1,m)))[kind])+(w,) for l in range(m+1)]))
    return [recover(row) for row in zip(*rows)]
def split(A):
    L=[];R=[]
    while A:
        L.append(A[0]);R.append(A[-1])
        A=[tuple((x+y)/2 for x,y in zip(a,b)) for a,b in zip(A,A[1:])]
    return L,R[::-1]
def half(A):
    return [list(v) for v in zip(*(split(row) for row in A))]
def fix(c):
    d=lcm(*(x.denominator for x in c))
    return tuple(int(x*d) for x in c)
def lines(B):
    return [[[fix(v) for r in group for v in r] for group in A] for A in B]
def grade(norm,vectors):
    i,j,k=norm;u=sum(map(abs,norm))
    a=b=0
    for x,y,z,w in vectors:
        p=i*x+j*y+k*z
        if p<=0:return 0
        if not b or p*b<a*w:a,b=p,w
    return F(a,b*u)
def gen(steps=5):
    choices=[z for z in product(range(-4,5),repeat=3) if gcd(*z)==1]
    cert=[]
    for name,r in radii.items():
        i=1 if name=='inner' else -1
        for k in [1,-1]:
            B=[[block(j,r,i,k,kind) for kind in range(3)] for j in range(4)]
            # A sector pair encloses a common join and covers every diagonal point from both sides.
            trials=[]
            for dep in range(steps+1):
                bins=lines(B);passages=[];ok=True
                for q,A in enumerate(bins):
                    C=bins[(q+1)%len(B)]
                    T=A[2]+C[2]
                    U=A[0]+C[0]+A[1]+C[1]
                    act=[]
                    for sg in [1,-1]:
                        V=T if sg==1 else [(-x,-y,-z,w) for x,y,z,w in T]
                        key,h=max((grade(g,V+U),g) for g in choices)
                        if not key:ok=False;break
                        act.append([h,key])
                    if not ok:break
                    passages.append(act)
                if ok:
                    cert.append(dict(side=name,cap=k,depth=dep,width=W,pairs=passages,
                           minimum=min(t for pair in passages for h,t in pair),prior_failures=trials))
                    break
                trials.append([dep,q,sg]);B=[list(x) for A in B for x in zip(*(half(G) for G in A))]
            else:raise RuntimeError('unknown at collar limit')
    return cert
if __name__=='__main__':
    for c in gen():print(c['side'],c['cap'],c['depth'],float(c['minimum']))
