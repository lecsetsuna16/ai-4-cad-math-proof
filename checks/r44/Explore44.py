"""Continuous 6-site search. Floating discovery, not used for certification."""
from Fine44 import *
def init():
    T=F(1,100);A=[];H0=[]
    for i,j in product(range(32),repeat=2):
        a,b=F(i,64),F(j,64);s=1-T/2
        c=min(F(1,4),3*(a+b)-1,(a*a+b*b)*s*s-T)-F(1,10**6)
        if c<=max(0,F(9,4)*(a+b)-F(7,4)) or not legal(a*s,b*s):continue
        if a*a+b*b-c<F(1,25):
            A.append(primitive([a,b,c,1]));H0.append((float(a),float(b),float(a*a+b*b-c)**.5))
    M=[sum(1<<k for k,(x,y,r)in enumerate(H0)if (x-a)**2+(y-b)**2>(r+t)**2)for a,b,t in H0]
    def branch(I,S):
        if len(S)==6:return S
        order=[];todo=I;c=0
        while todo:
            x=todo;c+=1
            while x:
                i=x.bit_length()-1;order.append((i,c))
                todo^=1<<i;x&=todo&~M[i]
        for i,k in reversed(order):
            if k+len(S)<6:break
            q=branch(I&M[i],S+[i])
            if q:return q
            I^=1<<i
    return [A[i]for i in branch((1<<len(A))-1,[])]
def positions(P):
    for i,(x,y,r) in enumerate(P):
        yield x,y
        for u,v,t in P[:i]:
            d=(x-u)**2+(y-v)**2
            if d==0 or d>(r+t)**2 or d<(r-t)**2:continue
            k=(d+r*r-t*t)/(2*d);l=math.sqrt(max(0,r*r/d-k*k))
            for L in [-l,l]:
                yield x+k*(u-x)+L*(v-y),y+k*(v-y)-L*(u-x)
def coverage(Z):
    P=[(a/d,b/d,math.sqrt((a*a+b*b-c*d)/(d*d)))for a,b,c,d in Z]
    cells=[{}for _ in range(6)];n=len(Z)
    for x,y in positions(P):
        i=next((i for i,(a,b,r)in enumerate(P[:6])if (x-a)**2+(y-b)**2<=r*r+1e-12),None)
        if i is None:continue
        m=sum(1<<k for k,(a,b,t)in enumerate(P)if (x-a)**2+(y-b)**2<=t*t+1e-12)
        cells[i].setdefault(m,[]).append((x,y))
    X=[]
    for U in cells:
        Y=[]
        for u in sorted(U,key=int.bit_count,reverse=True):
            if not any(u&v==u for v in Y):Y.append(u)
        X.append(Y)
    @lru_cache(None)
    def dfs(V,I):
        if not V:return ()
        if not I:return None
        T=[(j,m)for j in bits(I)for m in X[j]]
        if any(not any(m>>i&1 for _,m in T)for i in bits(V)):return
        L=min(([p for p in T if (p[1]>>i)&1]for i in bits(V)),key=len)
        for j,m in L:
            r=dfs(V&~m,I^(1<<j))
            if r is not None:return r+((j,m),)
    ans=dfs((1<<n)-1,63)
    if ans is None:return
    A=[]
    for j,m in ans:
        p=cells[j][m]
        q=tuple(F(round(2**20*sum(a)/len(a)),2**20)for a in zip(*p))
        A.append(q)
    return A
def cut(z):
    a,b,c,d=z;a=F(a,d);b=F(b,d);c=F(c,d);t=F(1,100)
    # Move toward a strict reference as far as possible, then clip to a dyadic approximation.
    def panel(k):
        e=F(k,2**25)
        return [x*(1-e)+F(y)*e for x,y in zip([a,b,c],[F(1,4),F(1,4),F(1,5)])]
    l,h=0,2**25
    while h-l>1:
        m=(h+l)//2
        if rad(primitive([*panel(m),1]),1,100)>0:l=m
        else:h=m
    x=panel(l)
    for r in (2**25,2**40,2**60):
        v=primitive([*[int(e*r)for e in x],r])
        if all(slack(v,q)>0 for q,_ in H)and rad(v,1,100)>0:return v
def run():
    Z=init()
    for k in range(60):
        R=coverage(Z)
        if R is None:
            print('continuous no 6, witnesses',len(Z));break
        U=list(map(row,R));V=vertices(H,U)
        L=sorted([(scale(z),z)for z in V if not bad(z,U)and rad(z,1,100)>0],reverse=True)
        print(k,len(Z),len(L),L[0][0]/D if L else None,flush=True)
        if not L:
            print('6 found',R);break
        n0=len(Z)
        for _,z in L[:6]:
            y=cut(z)
            if y and y not in Z:Z.append(y)
        if len(Z)>160 or n0==len(Z):break
    Path('Explore44.json').write_text(json.dumps(dict(witness=Z,plan=R),default=str))
if __name__=="__main__":run()
