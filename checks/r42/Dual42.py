"""Column generation in a finite site pool. One dual norm stencil per Bernstein row.
Basis exchanges are proposals only. A posteriori checking uses no LP solver."""
from Select42 import *
from itertools import chain
def rays(P,G,k):
    Z=inv([row(p,k)for p in P])
    return [apply(row(p,k),Z)for p in G]
def pivots(v,R,I):
    # Signed variables: + site i is 2i, - site i is 2i+1.
    n=len(v);m=len(R)
    z=list(v)
    steps=0
    signs=[1 if x>=0 else -1 for x in z]
    B=list(I);Y=[list(a)for a in R]
    for _ in range(400):
        e=next(((i,t)for i,a in enumerate(Y)for t in (1,-1)
                  if i not in B and t*sum(x*s for x,s in zip(a,signs))>1),None)
        if e is None:return tuple(B),steps
        i,t=e;d=Y[i]
        h,who,j=min((z[j]/d[j]*t,2*B[j]+int(signs[j]<0),j) for j in range(n) if d[j]*t*signs[j]>0)
        assert h>=0
        B[j]=i;signs[j]=t;steps+=1
        def transform(a):
            if a[j]==0:return a
            r=a[j]/d[j]
            y=[x-r*b if b else x for x,b in zip(a,d)];y[j]=r
            return y
        z=transform(z);Y=[transform(a) for a in Y]
    raise RuntimeError
def targets(projects,N):
    V=[wts((2*i,2*(i+d),2*N))for i in range(N+1)for d in (0,1)if i+d<=N]
    for k,A in enumerate(projects):
        for i,m in enumerate(V):
            Z=[vec(*A[j::3],m)for j in range(3)]
            for j,n in enumerate(V):yield (k,i,j),vec(*Z,n)
def build(N=4):
    G=grid(2);P,_=maxvol(1,2)
    I=tuple(G.index(p)for p in P);R=rays(P,G,1)
    bases=[I];allvals=[]
    def bank(B):
        A=[G[i]for i in B]
        return dict(targets(project(A,1),N))
    allvals.append(bank(I))
    picks=[];steps=0;lim=F(0)
    for key in allvals[0]:
        def norm(a):return F(sum(map(abs,a[:-1])),a[-1])
        v,k=min((norm(U[key]),j)for j,U in enumerate(allvals))
        if v>=F(249,100):
            B,s=pivots([F(x)for x in allvals[0][key][:-1]],R,I);steps+=s
            B=tuple(sorted(B))
            if B not in bases:
                bases.append(B);allvals.append(bank(B))
            k=bases.index(B)
            v=norm(allvals[k][key])
        lim=max(lim,v);picks.append(k)
    print('grid 2',N,'bases',len(bases),'pivots',steps,'bound',lim,float(lim),flush=True)
    return dict(N=N,bases=bases,picks=picks,C=lim,steps=steps,used=sorted(set(chain(*bases))))
def run():
    for N in [2,4,8]:
        out=build(N)
        if out['C']<F(5,2):break
    Path('Dual42.json').write_text(json.dumps(out,default=str,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
