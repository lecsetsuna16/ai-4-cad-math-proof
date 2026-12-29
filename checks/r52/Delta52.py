"""Bounds in native parameter boxes, sufficient to carry over the ambient embedding."""
from Codec52 import do,nets
from Cover52 import root,children,region
from Shell52 import b,a,width,domain
from fractions import Fraction as F
from math import lcm
from time import perf_counter
def full(P,R,k,limit=6):
    # paired net, scaled identically on every dyadic cell
    L=lcm(*(v.denominator for c in P+R for v in c))
    A=[[tuple(int(L*(x-y)) for x,y in zip(X,Y)) for X,Y in zip(R[i:i+6],P[i:i+6])] for i in range(0,48,6)]
    B=[[tuple(int(L*x) for x in X) for X in R[i:i+6]] for i in range(0,48,6)]
    def mag(x):return 2*max(map(abs,x[:3]))+3*abs(x[-1])
    def value(A,B,n):
        m=min(v[-1] for h in B for v in h)
        assert m>0
        u=max(mag(v) for h in A for v in h)
        w=max(abs(v[-1]) for h in A for v in h)
        def dex(A,B,d):
            T=max(mag([x-y for x,y in zip(r,s)]) for a,b in zip(A,A[1:]) for r,s in zip(a,b))
            R=max(abs(r[3]-s[3]) for a,b in zip(B,B[1:]) for r,s in zip(a,b))
            return d*n*(T*m+R*u)+16*w*m
        z=dex(A,B,7)+dex(list(zip(*A)),list(zip(*B)),5)
        return F(u,m),F(z,m*m)
    stack=[('',A,B)];tree='';witness=None;Lmax=Emax=0;miss=0
    while stack:
        s,A,B=stack.pop()
        i,j,w=region(s)
        l,r=domain(k,F(i,w),F(j,w));x,y=domain(k,F(i+1,w),F(j+1,w))
        if l>b or r>b or x< -b or y< -b:
            tree+='x';continue
        e,z=value(A,B,w)
        if z<F(3,10) and e<F(1,250):
            tree+='p'
        elif len(s)>=limit:
            tree+='!';miss+=1
            if witness==None:witness=s
        else:
            tree+='.'
            stack.extend((s+str(j),a,c) for j,(a,c) in reversed(list(enumerate(zip(children(A),children(B))))))
            continue
        Lmax=max(Lmax,z);Emax=max(Emax,e)
    return dict(first_limit=witness,over_target=miss,tree=tree,L=Lmax,E=Emax)
def replay(mode,n,T,sk,lim=5):
    A=[];d=do(mode,n,T,sk,True,A);B=nets(sk)
    rs=[full(c,h,s,lim) for c,h,s in zip(B,A,(1,-1))]
    E=max(r['E'] for r in rs);L=max(r['L'] for r in rs)
    U=L+E*(1+b)/width(a)
    return dict(mode=mode,n=n,T=T,skew=sk,depth=lim,scope=rs,uniform=E,derivative=L,volume=U,transfer=U<F(1,2),
        sep90=F(97827,10**6)-2*E>F(9,100),joint_ok=U<F(1,2) and F(97827,10**6)-2*E>F(9,100))
def all_cases():
    res=[]
    for mode,n,T,sk in [('source',16,0,False),('half',16,0,False),('both',16,0,False),('both',16,0,True),('source',24,2**22,False),('half',20,0,False),('half',24,0,False)]:
        r=replay(mode,n,T,sk);res.append(r)
        print(mode,n,T,sk,*[len(v['tree']) for v in r['scope']],*[round(float(r[k])*z,9) for k,z in [('uniform',1000),('derivative',1),('volume',1)]],r['joint_ok'])
    return res
if __name__=='__main__':all_cases()
