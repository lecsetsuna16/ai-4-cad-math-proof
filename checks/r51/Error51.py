"""Outward bounds at fixed parameter correspondence. Exact rationals."""
from fractions import Fraction as Q
from math import isqrt,comb
from Shell51 import V

def up(x):
    z=x.numerator*10**32
    return Q(-(-z//x.denominator),10**32)
def mag(v):
    t=sum(x*x for x in v)
    n=isqrt(t.numerator*10**64//t.denominator)
    return Q(n+int(n*n*t.denominator<t.numerator*10**64),10**32)
def jet_bounds(f,step):
    # complete tensor Bezier chart, only used for the single-span test B
    p,q=f['deg'];A=list(map(V,f['H']));assert len(A)==(p+1)*(q+1)
    m=min(row[3] for row in A);assert m>step
    B=[]
    for row in A:
        w=row[3];P=tuple(v/w for v in row[:3])
        X=[round(x/(2*step))*(2*step) for x in P]
        z=round(w/(2*step))*(2*step)
        B.append(tuple(x*z for x in X)+(z,))
    def D(L,i):
        if i:L=list(zip(*L))
        Z=[[tuple((len(L)-1)*(v-u) for u,v in zip(a,b)) for a,b in zip(x,y)] for x,y in zip(L,L[1:])]
        return list(zip(*Z)) if i else Z
    def sizes(P):
        Z=[P[i:i+q+1] for i in range(0,len(P),q+1)]
        V0={}
        for l,h in [(0,0),(1,0),(0,1),(1,1),(2,0),(0,2)]:
            M=Z
            for t in [0]*l+[1]*h:M=D(M,t)
            V0[l,h]=(max(mag(x[:3]) for v in M for x in v),max(abs(x[3]) for v in M for x in v))
        return V0
    err=[tuple(x-y for x,y in zip(a,b)) for a,b in zip(B,A)]
    P,D0,H=map(sizes,(A,err,B))
    mn=min(a[-1] for a in B)
    S={};Delta={}
    for i,j in [(0,0),(1,0),(0,1),(2,0),(1,1),(0,2)]:
        a=P[i,j][0];b=D0[i,j][0]
        for u in range(i+1):
            for v in range(j+1):
                if u+v==0:continue
                k=comb(i,u)*comb(j,v)
                a+=k*P[u,v][1]*S[i-u,j-v]
                b+=k*(D0[u,v][1]*S[i-u,j-v]+H[u,v][1]*Delta[i-u,j-v])
        S[i,j]=up(a/m)
        Delta[i,j]=up((b+D0[0,0][1]*S[i,j])/mn)
    def norm(T):return mag([T[1,0],T[0,1]]),mag([T[2,0],T[1,1],T[1,1],T[0,2]])
    E,F=norm(Delta);_,h=norm(S)
    sigma=Q(1,100);lo=sigma-E
    out=dict(Wmin=mn,lift=[list(h) for h in B],position_um=1000*Delta[0,0],first=E,second=F,sigma_lower=lo)
    if lo>0:
        n=up(2*E/sigma)
        c=(n+E/sigma)/lo
        err=(F+n*h)/lo**2+h*(1/sigma+1/lo)*c
        out.update(unit_normal_delta=n,curvature=up(err))
    return out
def series(f):
    from Edge51 import restriction,extrema
    from Shell51 import narrow
    out=[];sample=narrow(3)
    for b in [8,9,12,18,24,32,48,64]:
        r=jet_bounds(f,Q(1,2**(b+1)))
        a=r['lift']
        assert all(v[3]==w[3] for v,w in zip(a,f['H']))
        r['position_fixed_weight_um']=max(mag([(x-y)/v[3] for x,y in zip(v[:3],w[:3])]) for v,w in zip(a,f['H']))*1000
        xs=[v[0]/v[3] for v in a[::7]]
        ys=[v[1]/v[3] for v in a[:7]]
        assert all((v[0]/v[3],v[1]/v[3])==(xs[j//7],ys[j%7]) and (j%7==3 or v[2]==0) for j,v in enumerate(a))
        assert xs[0]==0 and xs[-1]==1 and all(t<s for t,s in zip(xs,xs[1:])) and ys==sorted(ys)
        assert all(v[3]==a[j//7*7][3] for j,v in enumerate(a))
        r['bits']=b
        r['geometric_after_inverse']='G2' if ys[1]>0 else 'singular'
        if ys[1]:
            r['registered']=extrema(restriction(sample['faces']['A'],dict(f,H=a),*[u['pc'] for u in sample['uses']],sample['space']))
        out.append(r)
    return out
