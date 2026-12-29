"""Optional numerical discovery. The two acceptance checkers do not import this file."""
from pathlib import Path
import json
import sys
if (Path(__file__).resolve().parents[2]/'work'/'scipy20').is_dir():
    sys.path.append(str(Path(__file__).resolve().parents[2]/'work'/'scipy20'))
import numpy as np
from scipy.optimize import linprog
h=(1/np.roots([960,-1680,1036,-225])[np.argmin(abs(np.roots([960,-1680,1036,-225]).imag))].real)**0.5
mx=1.484
def f(e,t=0):
 a,b,c,d,r = (h+e).T
 A=c/2
 u,v,w,y,z,g=-(A+b+a+t),-(A+b+t),-A-t,A-t,A+d-t,A+d+r-t
 p=u+v; q=u*v
 s=w+y; m=w*y
 k=z+g; l=z*g
 return 15+3*(q+m+l+p*s+p*k+s*k)+q*m+l*m+q*l+p*s*l+p*k*m+q*s*k+q*m*l
from itertools import combinations_with_replacement as cwr
def potential(D):
    pairs=[]
    for k in range(2,D+1):
        types=list(cwr(range(5),k))
        orbits={}
        for z in types:
            mirror=tuple(4-i for i in z[::-1])
            if z>mirror:continue
            t=tuple(i-z[0] for i in z)
            T=min(t,tuple(t[-1]-i for i in t[::-1]))
            orbits.setdefault(T,[]).append((z,mirror))
        for ORB in orbits.values():
            for x in ORB[:-1]:pairs.append((x,ORB[-1]))
    return pairs
def feat2(e,D=4):
    def term(z):
       v=1
       for i in z:v=v*e[:,i]
       return v
    return np.column_stack([term(a)+term(b)-term(c)-term(d) for ((a,b),(c,d)) in potential(D)]) 

# grids
def grid(n,slack=0):
 t=np.unique(np.r_[np.linspace(-h,mx-h,n),0.,-.2,-.08,.12])
 e=np.array(np.meshgrid(t,t,t,t,t,indexing='ij')).reshape(5,-1).T
 e=e[e[:,0]<=e[:,4]]
 b=e[(e[:,2]==0)].copy();a=b.copy()
 a[:,2]=-h;b[:,2]=mx-h
 for i in range(40):
    m=(a+b)/2
    ok=f(m)>=0
    a[ok]=m[ok];b[~ok]=m[~ok]
 e=np.r_[e,a];out=e[(f(e)>-1.e-10)&(np.linalg.norm(e,axis=1)>1e-6)]
 if slack:
    return out[(f(out,slack)>=0)&(f(out,-slack)>=0)]
 return out

def Fpoly(t=0.):
    # dict power basis in e
    roots=np.array([[1,1,.5,0,0],[0,1,.5,0,0],[0,0,.5,0,0],[0,0,-.5,0,0],[0,0,-.5,-1,0],[0,0,-.5,-1,-1]])
    p={():np.array([1.])}
    for row in roots:
        z={}
        for key,w in p.items():
            z[key]=z.get(key,0)+np.convolve(w,[row.sum()*h+t,1.])
            for j,x in enumerate(row):
                if x:
                    r=tuple(sorted((*key,j)))
                    z[r]=z.get(r,0)+w*x
        p=z
    return {k: v@np.array([1.,0.,1.,0.,3.,0.,15.])[:len(v)] for k,v in p.items()}
F=Fpoly()
g=np.array([F[(j,)] for j in range(5)])
assert abs(F[()])<1.e-10; F[()]=0.
def Qpoly(x,P):
    c={(i,):g[i] for i in range(5)}
    for ((a,b),(i,j)),v in zip(potential(P),x):
        for k,z in [(a,v),(b,v),(i,-v),(j,-v)]:c[k]=c.get(k,0)+z
    return c
def mat(C):
    M=np.zeros((5,5))
    for t,v in C.items():
        if len(t)==2:
            i,j=t
            M[i,j]+=v/2;M[j,i]+=v/2
    return M
def diff(a,b,lb=1.):
    return {k:a.get(k,0)-lb*b.get(k,0) for k in a.keys()|b.keys()}
from scipy.optimize import minimize
from numpy.linalg import norm
def compile_fun(p):
    # Horner automatically expand. derivative
    def rec(P):
        if not P:return lambda x:0.
        t=max(range(5),key=lambda i:sum(i in k for k in P))
        if all(t not in k for k in P):return lambda x,v=float(P.get((),0)):v
        x={};y={}
        for k,w in P.items():
            if t in k:
                b=list(k);b.remove(t);x[tuple(b)]=w
            else:y[k]=w
        return lambda v,a=rec(y),b=rec(x),j=t:a(v)+v[j]*b(v)
    terms=[rec(p)]
    for i in range(5):
        z={}
        for k,w in p.items():
            if i not in k:continue
            b=list(k);b.remove(i);z[tuple(b)]=w*k.count(i)
        terms.append(rec(z))
    def fun(v):
        z=list(map(float,v))
        return terms[0](z),np.array([t(z) for t in terms[1:]])
    return fun
def fT(E,p):
    D=(E*E).sum(1).clip(1.e-15)
    return np.c_[feat2(E,p)/D[:,None],-np.ones(len(E))],(E@g)/D
def optimize(p,degree=0,loops=12):
    shifts=[0] if degree==0 else [0,.2,-.2,.4,-.4]
    e=grid(7)
    for t in shifts:e=e[f(e,t)>-1.e-9]
    e=e[norm(e,axis=1)>.0002]
    T,w=fT(e,p)
    funs=[compile_fun(Fpoly(t)) for t in shifts]
    P=np.arange(0,len(T),max(1,len(T)//400))
    cons=[{'type':'ineq','fun':lambda x,j=j:funs[j](x)[0],'jac':lambda x,j=j:funs[j](x)[1]} for j in range(len(funs))]
    def solve(P):
        for i in range(60):
            sol=linprog(np.r_[np.zeros(T.shape[1]-1),-1],A_ub=-T[P],b_ub=w[P],bounds=(-50,50),method='highs')
            assert sol.success
            d=T@sol.x+w
            if d.min()>-1.e-6:return P,sol,d
            P=np.unique(np.r_[P,np.argpartition(d,90)[:90]])
        raise ValueError
    for loop in range(loops):
        P,sol,d=solve(P)
        x=sol.x;score=x[-1]
        print(p,degree,loop,round(score,6),len(P),flush=True)
        if score<=0:break
        Q=Qpoly(x,p);A=compile_fun(Q)
        def val(z):
            v,d=A(z);K=z@z
            return v-score*.95*K,d-2*score*.95*z
        z=P[sol.ineqlin.marginals<-1.e-8]
        New=[]
        H=mat(diff(Q,F));u=g/norm(g);B=np.eye(5)-np.outer(u,u)
        a,b=np.linalg.eigh(B@H@B+5*np.outer(u,u))
        for r,l in zip(a,b.T):
            if r<score-.0001:
                y=l*.0002
                v,t=funs[0](y);y-=t*v/(t@t)
                for yy in (y,y[::-1]):New.append(yy)
        for z0 in e[z]:
            r=minimize(val,z0,method='SLSQP',jac=True,constraints=cons,bounds=[(-h,mx-h)]*5,options={'maxiter':75,'ftol':1e-11})
            if r.fun<-1e-7 and all(fun(r.x)[0]>-1.e-7 for fun in funs):
                New.append(r.x)
        if not len(New):break
        Y=np.array(New);a,b=fT(Y,p);P=np.r_[P,np.arange(len(e),len(e)+len(Y))]
        T=np.r_[T,a];w=np.r_[w,b];e=np.r_[e,Y]
    return x
if __name__=='__main__':
    p=5
    x=optimize(p)
    result=[[round(float(r*1000)),list(a),list(c)] for ((a,b),(c,d)),r in zip(potential(p),x)]
    # compare only after discovery
    print('Matches saved coefficients:',result==json.loads(Path(__file__).with_name('shift.json').read_text()))
    print(json.dumps(result))
