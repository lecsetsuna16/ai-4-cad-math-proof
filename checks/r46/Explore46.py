"""Optional discovery by radial sources. No constraints on the final seven locations."""
from math import sqrt
from itertools import product
from functools import lru_cache
import sys,json
def bits(v):
    while v:
        b=v&-v;yield b.bit_length()-1;v-=b
def gen(rho,N=64):
    V=[]
    for i,j in product(range(-1,N//2+4),repeat=2):
        u=i/N;v=j/N
        if u+v<.29 or (u-.25)**2+(v-.25)**2<1/256 or u*u+v*v>.33:continue
        best=.023;ans=None
        for t,s in product([-1,-.75,-.5,-.25,0,.25,.5,.75,1,1.25],[-1,0,1]):
            r=t*rho;f=s*rho;L=1+r
            a=L*u-(r+f)/2;b=L*v-(r-f)/2
            if max(a,b)>=.5 or min(a,b)<0 or abs(r+f)>2*rho*(1+a/2) or abs(r-f)>2*rho*(1+b/2) or abs(r)>rho*(1+(a+b)/2):continue
            x=max(0,u);y=max(0,v)
            c=min(.25,3*(a+b)-1,L*(2*u*x+2*v*y-x*x-y*y)-.01*(1+a*x+b*y))-1e-7
            if c<=max(0,2.25*(a+b)-1.75)or not (119/32<=5+(L*(2*u-1)-c)/(1+a)<159/32):continue
            d=u*u+v*v-c/L
            if d<best:ans=(u,v,d,a,b,c,L);best=d
        if ans:V.append(ans)
    return V

def positions(P):
    for i,(x,y,r,*_)in enumerate(P):
        yield x,y
        for u,v,t,*_ in P[:i]:
            d=(x-u)**2+(y-v)**2
            if not d:continue
            k=(d+r-t)/(2*d);m=r/d-k*k
            if m<0:continue
            for L in [sqrt(m),-sqrt(m)]:yield x+k*(u-x)+L*(v-y),y+k*(v-y)-L*(u-x)
def proposal(P):
    import numpy as np
    A=np.array([x[:3]for x in P]);xy=np.array(list(positions(P)))
    data=np.packbits((A[:,0]-xy[:,0,None])**2+(A[:,1]-xy[:,1,None])**2<=A[:,2]+1e-12,axis=1,bitorder='little')
    D={}
    for j,t in enumerate(data):D.setdefault(int.from_bytes(t,'little'),[]).append(j)
    L=[]
    for u in sorted(D,key=int.bit_count,reverse=True):
        if not any(u&v==u for v in L):L.append(u)
    M=[sum(1<<i for i,k in enumerate(L)if k>>j&1)for j in range(len(P))]
    order=sorted(range(len(P)),key=lambda i:M[i].bit_count())
    @lru_cache(None)
    def dfs(V,n):
        if not V:return ()
        if not n:return None
        block=cnt=0;target=None
        for i in order:
            if V>>i&1 and not block&M[i]:
                if target is None:target=M[i]
                cnt+=1;block|=M[i]
                if cnt>n:return
        pool={L[i]&V:i for i in bits(target)}
        for m in sorted(pool,key=int.bit_count,reverse=True):
            if any(j!=m and m&j==m for j in pool):continue
            a=dfs(V^m,n-1)
            if a is not None:return (L[pool[m]],)+a
    R=dfs((1<<len(P))-1,7)
    if R:return np.array([xy[D[u]].mean(axis=0)for u in R])
def search(rho,N):
    import numpy as np
    P=gen(rho,N)
    Z=[]
    A=np.array([x[:3]for x in P]);v=A[:,2]*0+2
    for _ in range(7):
        j=np.argmax(v);Z.append(P[j]);v=np.minimum(v,((A[:,:2]-A[j,:2])**2).sum(axis=1)-A[:,2])
    for t in range(48):
        pts=proposal(Z)
        if pts is None:
            print('success',rho,len(Z),flush=True)
            return Z
        R=((A[:,:2,None]-pts.T)**2).sum(axis=1).min(axis=1)-A[:,2]
        if R.max()<=1e-10:break
        for _ in range(5):
            i=R.argmax()
            if R[i]<=1e-10:break
            Z.append(P[i])
            R[((A[:,:2]-A[i,:2])**2).sum(axis=1)<.035**2]=-100
        if len(Z)>240:break
    print('miss',rho,len(Z),pts.tolist(),flush=True)
if __name__=='__main__':
    z=search(.08,128)
    if z:open('Disk80.json','w').write(json.dumps(z))
