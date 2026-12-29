"""Dyadic split of triangular control rows. SciPy proposes a support, not a verdict."""
from Seek61 import *
def gauss(A,b):
    M=[list(r)+[z] for r,z in zip(zip(*A),b)];n=len(A)
    for j in range(n):
        k=next(k for k in range(j,len(M)) if M[k][j])
        M[k],M[j]=M[j],M[k]
        M[j]=[Q(x,M[j][j]) for x in M[j]]
        for k in range(len(M)):
            if k!=j and M[k][j]:M[k]=[t-M[k][j]*u for t,u in zip(M[k],M[j])]
    assert all(r[-1]==0 for r in M[n:])
    return [r[-1] for r in M[:n]]
def merge(Z,a,b,r=Q(1,2)):
    Y={}
    for k,row in Z.items():
        if not k[a]:Y[k]=row;continue
        bits=[]
        for j in range(k[a]+1):
            v=list(k);v[b]+=j;v[a]-=j
            bits.append(Z[tuple(v)])
        Y[k]=tuple(sum(comb(k[a],j)*x*r**j*(1-r)**(k[a]-j) for j,x in enumerate(col)) for col in zip(*bits))
    return Y
def make(q,S,cap=16,strategy=3,signed=False,precut=False):
    R=matrix(q);n=q+2;h=comb(n,2)
    A=np.array([R[i] for i in S],float).T/h
    lookup={tuple(R[i]):[(i,Q(1))] for i in S}
    @lru_cache(None)
    def mix(x):
        if x in lookup:return lookup[x]
        y=np.array(x,float)/h
        if signed:
            fit=linprog(np.ones(2*len(S)),A_eq=np.column_stack((A,-A)),b_eq=y,bounds=(0,None))
            if not fit.success or fit.fun>1.0100001:return None
            J=[i for i,w in zip(S,fit.x[:len(S)]-fit.x[len(S):]) if abs(w)>1e-11]
            try:w=gauss([R[i] for i in J],x)
            except (StopIteration,AssertionError):return None
            return list(zip(J,w)) if sum(map(abs,w))<=Q(101,100) else None
        M=A/np.where(y>0,y,1.e-12)[:,None]
        F=np.maximum(M.max(axis=0),1.)
        a=linprog(1/F,A_eq=M/F,b_eq=np.sign(y),
                    bounds=(0,None),method='highs-ds',options=dict(primal_feasibility_tolerance=1e-9))
        if not a.success:return None
        J=[t for t,v in zip(S,a.x) if v>1e-12]
        try:y=gauss([R[i] for i in J],x)
        except (StopIteration,AssertionError):return None
        return list(zip(J,y)) if min(y)>=0 else None
    ct=[0,0]
    def solve(T,Z,d):
        ct[0]+=1
        Y=[]
        for k,x in Z.items():
            r=mix(x)
            if r is not None:Y.append(r);continue
            if d==cap or ct[0]>(155 if precut else 2000):
                print('cap',T,k,d,ct,flush=True)
                a=linprog(-np.array(x,float),A_ub=A.T,b_ub=np.zeros(len(S)),bounds=(-1,1))
                print(a.fun,a.x.round(4).reshape(3,q+1),flush=True)
                return None
            i,j=max(combinations(range(3),2),key=lambda p:sum((x-y)**2 for x,y in zip(T[p[0]],T[p[1]])))
            if strategy:
                for t,V in enumerate(T):
                    if d>=4 and (V in ((0,1),(1,0)) and k[t]>=1 or (V[0]==Q(1,2) and V[1] in (0,1)) and k[t]>=2):
                        i,j=[m for m in range(3) if m!=t];break
            if d==0 and precut:i,j=0,2
            ratio=Q(1,2)
            if q>=4:
                for t,z in enumerate(T):
                    if z not in ((0,1),(1,0)) or t in (i,j):continue
                    def form(v):return 2*abs(v[0]-z[0])-abs(v[1]-z[1])
                    A0,B0=form(T[i]),form(T[j])
                    if A0*B0<0:ratio=A0/(A0-B0)
            o=[]
            for a,b,r in [(i,j,ratio),(j,i,1-ratio)]:
                V=T[:];V[a]=tuple(x+r*(y-x) for x,y in zip(T[a],T[b]))
                v=solve(V,merge(Z,a,b,r),d+1)
                if v is None:return None
                o.append(v)
            return [i,j,*o] if ratio==Q(1,2) else [i,j,*o,ratio]
        ct[1]+=1
        return dict(weights=Y)
    W=[]
    for b in [0,1]:
        t=Q(b);T=[(1-t,t),(t,1-t),(t,t)]
        Z={(i,j,n-i-j):tuple(R[(n+1)**2-1-i*(n+1)-j if b else i*(n+1)+j]) for i in range(n+1) for j in range(n-i+1)}
        c=solve(T,Z,0)
        if c is None:return None
        W.append(c)
    print('verified proposal',q,len(S),ct,mix.cache_info(),flush=True)
    return dict(q=q,S=S,trees=W)
if __name__=='__main__':
    for a in sys.argv[1:]:
        q=int(a)
        d=json.loads((root/f'cuts{q}.json').read_bytes())
        for j,S in enumerate(d['proposals'][:2]):
            G=make(q,S)
            if G:
                (root/f'blend{q}.json').write_text(json.dumps(G,default=str,separators=(',',':')),encoding='ascii')
                break
