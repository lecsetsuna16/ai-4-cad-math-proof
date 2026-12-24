"""Visible geometry only. Rational collocation, exchange and local projection certificates."""
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
from math import lcm
import json
if not __debug__:raise RuntimeError
s=F(1,2)
def D(x,y):return 1+x*y/4
def in_domain(x,y):
    return 0<=x<=1 and 0<=y<=1 and all((x-t)**2+(y-t)**2>=F(1,256) for t in (s/2,3*s/2))
def basis(x,kind):
    h=max(F(0),x-s)
    return [F(1),x,x*x]+([h*h] if kind else [])+([h] if kind==2 else [])
def row(p,kind):
    x,y=p;d=D(x,y);return [a*b/d for a,b in product(basis(x,kind),basis(y,kind))]
def inv(A):
    n=len(A);assert all(len(r)==n for r in A)
    M=[list(r)+[F(j==i)for j in range(n)]for i,r in enumerate(A)]
    for k in range(n):
        i=next((i for i in range(k,n)if M[i][k]),None)
        if i is None:return None
        M[k],M[i]=M[i],M[k];p=M[k][k]
        M[k]=[x/p for x in M[k]]
        for i in range(n):
            if i!=k and M[i][k]:
                f=M[i][k];M[i]=[x-f*y for x,y in zip(M[i],M[k])]
    return [r[n:]for r in M]
def apply(a,M):
    v=[F(0)]*len(M[0])
    for x,r in zip(a,M):
        if x:
            for k,b in enumerate(r):
                if b:v[k]+=x*b
    return v
def project(pts,k):
    B=inv([row(p,k)for p in pts])
    if B is None:return
    blocks=[]
    for u,v in product(range(1+(k>0)),repeat=2):
        samples=[]
        for i,j in product(range(3),repeat=2):
            x,y=[F(2*a+b,2+2*(k>0))for a,b in ((u,i),(v,j))]
            samples.append([z*D(x,y)for z in apply(row((x,y),k),B)]+[D(x,y)])
        H=lcm(*(v.denominator for a in samples for v in a))
        blocks.append([tuple(int(t*H)for t in a)for a in samples])
    return blocks
def wts(i):
    # coefficients of restricted Bernstein control i=left, middle or right via polar form
    a,b,n=i
    return ((2*a*b- (a+b)*3*n//2+n*n),2*((a+b)*n-2*a*b),2*a*b-(a+b)*n//2)
def vec(a,b,c,p):
    i,j,k=p
    if not j and not k:return tuple(i*v for v in a)
    if not i and not k:return tuple(j*v for v in b)
    if not i and not j:return tuple(k*v for v in c)
    return tuple(i*x+j*y+k*z for x,y,z in zip(a,b,c))
def measure(P,N=8):
    # N subdivisions. use scale 2N in univariate polar form
    R=[wts((2*i,2*(i+d),2*N))for i in range(N+1)for d in (0,1)if i+d<=N]
    vals=[]
    for A in P:
        best=F(0);at=None
        for i,m in enumerate(R):
            z=[vec(*A[j::3],m)for j in range(3)]
            for j,n in enumerate(R):
                a=vec(*z,n);r=sum(map(abs,a[:-1]));assert a[-1]>0 and sum(a[:-1])==a[-1]
                if r*best.denominator>best.numerator*a[-1]:
                    best=F(r,a[-1]);at=(i,j)
        vals.append([best,at])
    return vals
def score(pts,k,N=8):
    z=project(pts,k)
    if not z:return F(10**12)
    return max(t[0]for t in measure(z,N))
def grid(b):
    g=[F(i,1<<b)for i in range((1<<b)+1)]
    return [p for p in product(g,repeat=2)if in_domain(*p)]
def tensor(k):
    L=[[F(0),s,F(1)],[F(0),s/2,3*s/2,F(1)],[F(i,4)for i in range(5)]][k]
    return list(product(L,repeat=2))
def maxvol(k,b):
    G=grid(b);A=[row(p,k)for p in G]
    R=[r[:]for r in A];P=[]
    for j in range(len(A[0])):
        # exact row pivot on each leading column
        t=max(range(len(G)),key=lambda i:abs(R[i][j]))
        if not R[t][j]:return None,0
        P.append(t);L=[v/R[t][j]for v in R[t]]
        R=[[a-r[j]*w for a,w in zip(r,L)]if r[j] else r for r in R]
    swaps=0
    while True:
        z=inv([A[i]for i in P]);assert z
        t,i,j=max((abs(v),i,j)for i in range(len(G))for j,v in enumerate(apply(A[i],z)))
        if t<=1:return [G[i]for i in P],swaps
        P[j]=i;swaps+=1
def repair(k,b):
    # use only the physical cell containing each cut node, retain all other sites
    T=tensor(k);risk=[i for i,p in enumerate(T)if not in_domain(*p)]
    choices=[]
    for i in risk:
        x,y=T[i]
        choices.append([p for p in grid(b)if abs(p[0]-x)<s/2 and abs(p[1]-y)<s/2])
    count=0;res=[]
    for a in product(*choices):
        P=list(T)
        for i,p in zip(risk,a):P[i]=p
        q=score(P,k,4);count+=1;res.append((q,P))
    return min(res) if res else None,count
def coords(P,b):
    assert all(int(z*(1<<b))==z*(1<<b)for p in P for z in p)
    return [[int(x*(1<<b)),int(y*(1<<b))]for x,y in P]
def run():
    examples=[]
    for k,b in [(0,1),(1,2),(1,3),(2,2),(2,3),(2,4)]:
        if b==4 and examples[-1].get('enough_both'):continue
        candidates=[];notes=[]
        if b<=3:
            P,j=maxvol(k,b)
            if P:candidates.append(('exchange',P))
            notes.append(['maxvol_swaps',j])
        if b<=3:
            a,c=repair(k,b);notes.append(['replacements',c])
            if a:candidates.append(('repair',a[1]))
        else:
            P=tensor(k)
            for i,(x,y) in enumerate(P):
                if not in_domain(x,y):P[i]=(x+(1 if x<s else -1)*F(1,16),y)
            candidates.append(('edge',P))
        obj=dict(k=k,b=b,n=(k+3)**2,available=len(grid(b)),runs=notes,choices=[])
        for tag,P in candidates:
            z=measure(project(P,k),16);C=max(v[0]for v in z)
            obj['choices'].append(dict(tag=tag,sites=coords(P,b),C=C,blocks=z))
        if candidates:
            v=min(obj['choices'],key=lambda x:x['C'])
            obj.update(best=v['tag'],enough_both=v['C']<F(5,2))
        print(k,b,len(grid(b)),notes,[(r['tag'],str(r['C']),float(r['C']))for r in obj['choices']],flush=True)
        examples.append(obj)
    Path('Plan42.json').write_text(json.dumps(examples,default=str,indent=1),encoding='utf8')
if __name__=='__main__':run()
