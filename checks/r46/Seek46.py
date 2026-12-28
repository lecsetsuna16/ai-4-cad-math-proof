"""Optional separation oracle with circular Bernstein majorants. All answers are independently checked."""
from Explore46 import proposal
import sys
if len(sys.argv)>1:sys.path.insert(0,sys.argv[1])
from scipy.optimize import linprog
import numpy as np
from itertools import product
from pathlib import Path
import json
def coeff(x,y,z,t):
    def bb(x,y):return [(1-x)*(1-y),x+y-2*x*y,x*y]
    return (x+y,z+t,-1,*[p*q for p in bb(x,y)for q in bb(z,t)][1:-1],-(x+y),-(z+t),1,x*y+z*t)
def grid(N):
    I=[(i/N,(i+k)/N)for i in range(N)for k in (0,1)]+[(1,1)]
    A=np.array([coeff(x,y,u,v)for x,y in I for u,v in I])
    row=np.unique(A,axis=0);return row
def optimize(S,rho,N):
    # a,b,c,H_1..7, X,Y,C,L   f <= L(2 o.q-|q|^2-C/L)
    G=grid(N);A=[];b=[]
    def add(rr,r):
        v=np.zeros(14)
        for i,t in rr.items():v[i]=t
        A.append(v);b.append(r)
    add({0:-3,1:-3,2:1},-1.0000002)
    add({0:9,1:9,2:-4},6.999999)
    for k,(i,j)in enumerate(list(product(range(3),repeat=2))[1:-1]):
        for s in [1,-1]:add({0:-rho*i/2,1:-rho*j/2,k+3:s},rho-1e-7)
    # P20 absolute Z
    add({0:-(2+5-119/32),2:1,8:-1},4-119/32-1e-7)
    for x,y in S:add({10:2*x,11:2*y,12:-1,13:-x*x-y*y},-2e-7)
    bounds=[(0,.4999999)]*2+[(1e-7,.25)]+[(None,None)]*10+[(.65,1.45)]
    R=np.vstack([G,A]);T=np.array(list(G[:,-1]-1e-7)+b)
    def lp(p):
        x,y=p
        w=np.array(coeff(x,x,y,y));w[10:]=0;w[0]-=.01*x;w[1]-=.01*y
        z=linprog(-w,R,T,bounds=bounds,method='highs')
        if z.success:
            U,V,C,L=z.x[10:]
            return -z.fun-x*x-y*y-.01,[U/L,V/L,(U**2+V**2)/L**2-C/L]+list(z.x)+[x,y]
        return -1,None
    return lp
def go(h,n):
    L=[];S=[];angles=np.arange(0,1.571,.04)
    initial=[(i/16,j/16)for i,j in product(range(10),repeat=2)if i+j>=4 and .047< (i*i+j*j)/256 <.32 and (i-4)**2+(j-4)**2>=1]
    initial+=[(0,.5),(.5,0),(.5,.1),(.1,.5),(.375,0),(0,.375)]
    for it in range(48):
        lp=optimize(S,h,n);R=[lp(p)for p in initial]
        R.sort(key=lambda p:-p[0]);K=[]
        for m,z in R:
            if m < -.00065 or z is None:break
            if any((x[0]-z[0])**2+(x[1]-z[1])**2<.065**2 for x in K):continue
            # optimize the hidden position on each current tableau
            for _ in range(6):
                x,y=z[-2:]
                def ev(u,v):return np.dot(coeff(u,u,v,v)[:10],z[3:13])-u*u-v*v-.01*(1+u*z[3]+v*z[4])
                def opt(f):
                    p,q,r=f(0),f(.5),f(1)
                    d=2*(p+r-2*q);return max(0,min(1,(p+d-r)/(2*d)))
                u=opt(lambda a:ev(a,y));v=opt(lambda a:ev(u,a))
                if (u-.25)**2+(v-.25)**2<1/256 or (u-x)**2+(v-y)**2<1e-10:break
                l,t=lp((u,v))
                if l<=m:break
                m,z=l,t
            if m>1e-7:
                u,v=z[-2:]
                t=.92*m/(m+.01*(1+(u+v)/4)-(.5*(u+v)-u*u-v*v-.1875))
                ref=[.25,.25,.1875]+[0]*7+[.25,.25,.1875,1]
                p=[float(a+t*(b-a)) for a,b in zip(z[3:17],ref)]
                X,Y,C,M=p[10:]
                K.append([X/M,Y/M,(X*X+Y*Y)/(M*M)-C/M]+p+[u,v])
            if len(K)>=7:break
        if not K:print('no separation',it,len(L),h);return
        L+=K
        S=proposal(L)
        if S is None:
            print('EXCLUDED',it,len(L),h,flush=True)
            Path('Discover'+str(int(h*1000))+'.json').write_text(json.dumps([h,n,[[float(v)for v in z]for z in L]]))
            return
        if it%10==0:print(it,len(L),h,flush=True)
        if len(L)>285:break
if __name__=='__main__':go(float(sys.argv[2]),int(sys.argv[3]))
