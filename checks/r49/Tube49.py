"""Task-independent registered reconstruction + jets. Exact integer homogeneous arithmetic."""
from Surface49 import *
from Bound49 import micro
from math import gcd

def evaluate(tab,point):
    z=[coeff(k,point) for k in tab];h=lcm(*(v.denominator for v in z))
    c=[int(v*h) for v in z]
    P=[sum(a*b for a,b in zip(w,c)) for w in zip(*tab.values())]
    G=gcd(*P)
    return [tuple(k//G for k in P[i:i+4]) for i in range(0,len(P),4)]
def midpoint(pref):return tuple(sum(interval(x))/2 for x in pref)
def fracmax(v):
    a,b=0,1
    for x,y in v:
        if x*b>a*y:a,b=x,y
    return F(a,b)
def normcap(P):
    return fracmax((x*x+y*y+z*z,w*w) for x,y,z,w in P)
@lru_cache(None)
def convolution(m,n):
    A=tuple((i,j) for i in range(m) for j in range(n))
    scales=[comb(m-1,i)*comb(n-1,j) for i,j in A]
    B=[comb(2*m-2,i)*comb(2*n-2,j) for i in range(2*m-1) for j in range(2*n-1)]
    r=lcm(*B)
    D=[]
    for i,(a,b) in enumerate(A):
        for j,(u,v) in enumerate(A):
            k=(a+u)*(2*n-1)+b+v
            D.append((i,j,k,scales[i]*scales[j]*(r//B[k])))
    return D
def relative(A,B,mn):
    m,n=mn
    P=[[0]*4 for i in range((2*m-1)*(2*n-1))]
    for i,j,k,c in convolution(m,n):
        x,y,z,w=A[i];a,b,f,t=B[j]
        g=P[k];g[0]+=c*(x*t-a*w);g[1]+=c*(y*t-b*w)
        g[2]+=c*(z*t-f*w);g[3]+=c*w*t
    return P
def jet(P,B,mn):
    # R, Lu, Lv are rounded up to 1e-6 um or um per unit UV.
    m,n=mn
    R=micro(normcap(P),True)
    den=min(a[3] for a in P)
    assert den>0
    res=[R]
    for step,l,p in ((n,B[1]-B[0],m-1),(1,B[3]-B[2],n-1)):
        Z=[tuple(v-w for v,w in zip(P[k+step],P[k])) for k in range(len(P)-step)
           if step!=1 or k%n!=n-1]
        num=micro(F(max(a*a+b*b+c*c for a,b,c,t in Z),den**2),True)
        der=(num+R*max(abs(a[3]) for a in Z)/den)*p/l
        res.append(micro(der**2,True))
    return res
def drift(A,C,B,mn):
    # log D slopes relative to the same center. Zero for proportional denominators.
    m,n=mn
    w=[a[3] for a in A];v=[a[3] for a in C]
    diff=[a*v[0]-b*w[0] for a,b in zip(w,v)]
    amp=max(map(abs,diff));tmp=[]
    for step,l,p in ((n,B[1]-B[0],m-1),(1,B[3]-B[2],n-1)):
        def M(z):return max(abs(a-b) for j,(a,b) in enumerate(zip(z,z[step:]))
                       if step!=1 or j%n!=n-1)
        b=p*(M(diff)*max(v)+amp*M(v))/(l*min(w)*min(v)*v[0])
        tmp.append(micro(b*b,True))
    return tmp
def tube(engine,pref,flag,jet0=False):
    # First order in UV. Exact variation over a common set of driver vertices.
    mid=midpoint(pref);box=Trim(engine.g,flag);rows=[]
    for i,(B,T) in enumerate(zip(engine.blocks,engine.tab)):
        why=box.out(B)
        if why:
            rows.append(dict(block=i,out=why));continue
        m,n=engine.mn;C=evaluate(T,mid);vals=[];slopes=[]
        for x in vertices(pref):
            A=evaluate(T,x)
            slopes.append(drift(A,C,B,(m,n)))
            if jet0:
                a=tuple(engine.c)
                Z=[(x+a[0]*w,y+a[1]*w,z+a[2]*w,w) for x,y,z,w in A]
                vals.append(jet(Z,B,(m,n)))
            else:
                P=relative(A,C,(m,n))
                vals.append(jet(P,B,(2*m-1,2*n-1)))
        r,a,b=[max(k) for k in zip(*vals)]
        u,v=[max(k) for k in zip(*slopes)]
        rows.append(dict(block=i,vertex=[r,a,b],log=[u,v],cap=[r,a+r*u,b+r*v]))
    assert rows
    return dict(pref=pref,flag=flag,ref='registered_reference' if jet0 else 'midpoint',
        blocks=rows,maxima=[max(k) for k in zip(*(r['cap'] for r in rows if 'cap' in r))])
def estimate(t):
    r,u,v=vec(t['maxima'])
    return float(r),float(u),float(v)

def derivative_all(engine,pref):
    # Independent bound on *all* first derivatives vs the reference, including
    # envelopes crossing driver corners (bounds of the separate numerator/denominator).
    rows=[]
    for B,H in zip(engine.blocks,engine.hull(pref)):
        m,n=engine.mn;R=micro(max(F(sum(max(abs(p[2*j]+engine.c[j]*w),abs(p[2*j+1]+engine.c[j]*w))**2
                                    for j in range(3)),w*w) for p in H for w in p[6:8]),True)
        den=min(a[6] for a in H)
        s=[R]
        for step,l,p in ((n,B[1]-B[0],m-1),(1,B[3]-B[2],n-1)):
            V=[]
            for k in range(len(H)-step):
                if step==1 and k%n==n-1:continue
                v,w=H[k+step],H[k]
                V.append([max(abs(v[j]-w[j+1]),abs(v[j+1]-w[j])) for j in range(0,8,2)])
            r0=R+sum(map(abs,engine.c))
            b=(micro(F(max(a*a+b*b+c*c for a,b,c,t in V),den**2),True)
                +r0*max(row[-1] for row in V)/den)*p/l
            s.append(micro(b*b,True))
        rows.append(s)
    return dict(rows=rows,maxima=[max(k) for k in zip(*rows)])
