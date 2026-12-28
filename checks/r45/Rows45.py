"""Positive-weight XYZ panel. Only linear combinations are proposed in floating point.
Verification is integer-only. Q = (1,u,v,u^2+v^2,B_01,...,B_21) in blossom coordinates."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from math import lcm
from Tables45 import keep,menu,envelope
from pathlib import Path
import json, gzip
P=[(i,j)for i,j in product(range(3),repeat=2)if (i,j)not in [(0,0),(2,2)]]
CORNERS=sorted(set(envelope([])))
K=36
V=[tuple(int(v*K)for v in r)for r in CORNERS]
assert all(tuple(F(v,K) for v in w)==r for w,r in zip(V,CORNERS))
def at(i,j,d,k=0,l=0):
    def u(i,k):
        a,b=i+int(k>1),i+int(k>0)
        return a+b,a*b,[(d-a)*(d-b),d*(a+b)-2*a*b,a*b]
    x,s,A=u(i,k);y,t,B=u(j,l)
    return (2*d**4,x*d**3,y*d**3,2*(s+t)*d*d,*(2*A[p]*B[r] for p,r in P))
def addr(x,y):
    q=lcm(x.denominator,y.denominator)
    return at(int(x*q),int(y*q),q)
def fl(a):return [x/a[0]for x in a]
def obj(a,t):
    _,x,y,z,*b=fl(a)
    return [(2-t)*x,(2-t)*y,-1]+b+[-1,-x,-y,-z-t]
def problem(S,h,s):
    # State = a,b,c,seven signed directional moments, lambda0, lambdaA, lambdaB.
    # A cone constraint at any row implies the directional constraint there.
    # Suffix uses a necessary outer relaxation also in seeking multipliers.
    R=[obj(p,0)for p in S]
    def add(r,idx={}):
        q=[0.]*13+[r]
        for i,v in idx.items():q[i]=float(v)
        R.append(q)
    for i,t in enumerate([.5,.5,.25]):
        add(-t,{i:1});add(0,{i:-1})
    add(1,{0:-3,1:-3,2:1});add(-7,{0:9,1:9,2:-4})
    for k,(i,j)in enumerate(P):
        for a in (-1,1):add(-h,{0:-h*i/2,1:-h*j/2,k+3:a})
    add(-s,{10:1})
    for i in [11,12]:add(0,{10:-.5,i:1})
    return R
def simplex(R,O,k):
    # Feasible slack basis at (1/4,1/4,3/16), +/- for 10 free columns.
    a=[z[:13]+[-v for v in z[:10]]+[-z[-1]-.25*(z[0]+z[1])-.1875*z[2]] for z in R]
    n=23;m=len(a)
    basic=list(range(n,n+m));cols=list(range(n))
    a.append(O[:13]+[-v for v in O[:10]]+[0.])
    for loop in range(160):
        j=max(range(n),key=lambda t:a[m][t])
        if a[m][j]<1e-10:break
        i=min((i for i in range(m)if a[i][j]>1e-11),
              key=lambda i:(round(max(a[i][-1],0.)/a[i][j],12),basic[i]),default=None)
        if i is None:break
        cols[j],basic[i]=basic[i],cols[j];p=a[i][j];a[i][j]=1.
        b=[x/p for x in a[i]];a[i]=b
        for t in range(m+1):
            d=a[t][j]
            if d and t!=i:
                a[t][j]=0.
                a[t]=[x-d*y for x,y in zip(a[t],b)]
    lam=[0.]*k
    for j,y in enumerate(cols):
        if n<=y<n+k:lam[y-n]=max(0.,-a[m][j])
    vals=[0.]*n
    for i,q in enumerate(basic):
        if q<n:vals[q]=a[i][-1]
    z=[vals[i]-vals[13+i]for i in range(10)]
    for i,b in enumerate((.25,.25,.1875)):z[i]+=b
    return lam,z+vals[10:13]
def polar_factors(g,h,t):
    # |X|,|Y|<=gD. If a violation is possible, Z/D>ell and |X/Z|,|Y/Z|<g/ell.
    # The joint direction is shared by all sites for this coefficient.
    ell=F(5) if (5+t)**2-2*g*g>=25 else F(49,10)
    assert (5+t)**2-2*g*g>=ell*ell and ell>0
    return h+2*g*g/ell,5*g*g/(ell*ell)
def outside(i,j,d):
    return (16*sum(max(abs(4*a-d),abs(4*a+4-d))**2 for a in (i,j))<d*d or
        9*(max(abs(4*i-3*d),abs(4*i+4-3*d))**2+max(abs(4*j-2*d),abs(4*j+4-2*d))**2)<d*d)
class Prover:
    def __init__(self,S,g,h,t=F(1,100),kind='joint',limit=13):
        self.S=S;assert all(keep(*q)for q in S)
        self.sites=list(map(lambda p:addr(*p),S))
        assert kind in ('joint','z','independent_hom','local')
        self.kind=kind;self.g=g;self.h=h;self.t=t;self.limit=limit
        H,J=polar_factors(g,h,t)
        if kind=='z':
            H,J=h,F(0)
            assert 2*g*g<5
            t=t-2*g*g/F(10) # safe if t>=g^2/5
            assert t>=0
        self.R=problem(self.sites,float(H),float(J));self.hh=H;self.js=J;self.goal=t
        self.unit=2*lcm(H.denominator,J.denominator,t.denominator)
        self.tau=int(t*self.unit);self.land=int(H*self.unit)//2;self.jsig=int(J*self.unit)
        self.rows=[];self.ids={};self.leaves={};self.cache={};self.calls=0;self.worst=None
        self.lscale=lcm(*(p[0]for p in self.sites),1)*2**26
        self.X=[(k,tuple(y*(self.lscale//(2**26*p[0])) for y in p)) for k,p in enumerate(self.sites)]
    def linear(self,L):
        if L not in self.ids:
            self.ids[L]=len(self.rows);self.rows.append(L)
        return self.ids[L]
    def boost(self,p):
        if self.kind!='local':return self.land,self.jsig,self.tau,self.unit
        # maximum movable mass of this single blossom coefficient
        M=sum(p[4:]);A=sum(i*t for (i,j),t in zip(P,p[4:]));B=sum(j*t for (i,j),t in zip(P,p[4:]))
        def ceil(a,b):
            y=2*(K*p[0]+a*p[1]+b*p[2])
            return (1024*(2*K*M+a*A+b*B)+y-1)//y
        m=max(ceil(a,b)for a,b,c in V)
        assert 0<=m<=1024
        r,s=polar_factors(self.g*F(m,1024),self.h,self.t)
        # r above has m squared, only one factor multiplies the global XY box.
        ell=5
        assert (5+self.t)**2-2*self.g**2>=25
        r=self.h+2*self.g*self.g*F(m,1024)/ell
        u=2*lcm(r.denominator,s.denominator,self.t.denominator)
        return int(r*u)//2,int(s*u),int(self.t*u),u
    def bound(self,p,L):
        S=self.lscale
        z=[x*S for x in p]
        for k,v in L:
            d=v*p[0]
            z=[b-d*u for b,u in zip(z,self.X[k][1])]
        A,X,Y,Q,*B=z;B=list(map(abs,B))
        e=sum(B);i=sum(b*x for b,(x,y)in zip(B,P));j=sum(b*y for b,(x,y)in zip(B,P))
        if self.kind=='independent_hom':
            e=e*2;i=j=0
        h,s,t,z1=self.boost(p)
        c0=(h*2*e-Q*z1-t*p[0]*S)*K
        cx=2*X*z1+h*i-t*p[1]*S
        cy=2*Y*z1+h*j-t*p[2]*S
        return max(c0+cx*a+cy*b-A*c*z1+s*max(0,-A*K-X*a-Y*b) for a,b,c in V)
    def verify(self,p):
        if p in self.cache:return self.cache[p]
        k=len(self.sites);self.calls+=1
        lam,z=simplex(self.R,obj(p,float(self.goal)),k)
        L=tuple((i,v)for i,l in enumerate(lam)if (v:=round(l*2**26))>0)
        if self.bound(p,L)<=0:
            a=self.linear(L);self.cache[p]=a;return a
        return None
    def cell(self,i=0,j=0,d=1,path=''):
        if outside(i,j,d):
            self.leaves[path]='out';return True
        row=[]
        for k,l in [(0,0),(2,2),(2,0),(0,2),(1,1),(1,0),(1,2),(0,1),(2,1)]:
            p=at(i,j,d,k,l);res=self.verify(p)
            if res is None:
                if d>=2**self.limit:
                    self.worst=[i,j,d,k,l];return False
                return all(self.cell(2*i+r,2*j+s,2*d,path+str(r*2+s)) for r,s in product(range(2),repeat=2))
            row.append(res)
        self.leaves[path]=row
        return True
    def solve(self):
        ok=self.cell()
        print(self.kind,str(self.g),str(self.h),str(self.t),len(self.S),'OK'if ok else 'unknown',
              self.calls,len(self.leaves),self.worst,flush=True)
        if ok:
            return dict(type=self.kind,g=self.g,h=self.h,t=self.t,sites=self.S,rows=self.rows,leaves=self.leaves)
if __name__=='__main__':
    for S in (menu('A'),menu('B')):
        for h in [F(1,256),F(1,128)]:
            Prover(S,h,h).solve()
