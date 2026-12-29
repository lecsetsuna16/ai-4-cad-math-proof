from Upper60 import *
def matrix(n):
    ids=[(i,j,n-i-j) for i in range(n+1) for j in range(n-i+1)]
    H=[[comb(n,i)*comb(n-i,j)*x**i*y**j*z**k for i,j,k in ids] for x,y,z in ids]
    n0=len(H)
    M=[list(map(Q,v))+[Q((i==j)*n**n) for j in range(n0)] for i,v in enumerate(H)]
    for k in range(n0):
        M[k]=[x/M[k][k] for x in M[k]]
        for i in range(n0):
            if i!=k and M[i][k]:M[i]=[x-M[i][k]*y for x,y in zip(M[i],M[k])]
    return ids,[r[n0:] for r in M]
def fan(S,n):
    ids,W=matrix(n)
    @lru_cache(None)
    def express(row0):
        d=linprog(np.ones(len(S)),A_eq=A[S].T,b_eq=list(map(float,row0)),bounds=(0,None))
        if not d.success:return None
        try:z=exact([i for i,x in zip(S,d.x) if x>1e-9],row0)
        except (AssertionError,StopIteration):return None
        return z if all(w>0 for i,w in z) else None
    def middle(a,b):return tuple((x+y)/2 for x,y in zip(a,b))
    def solve(T,depth):
        V=[H(*(sum(x*y for x,y in zip(col,b))/n for col in zip(*T))) for b in ids]
        R=[]
        for i,r in enumerate(W):
            vec=tuple(sum(x*y for x,y in zip(col,r)) for col in zip(*V))
            d=express(vec)
            if d is None:
                if depth>=12:
                    print('fail',n,T,ids[i]);return False
                # Bisect the edge with the greatest length
                a,b=max(combinations(range(3),2),key=lambda v:sum((x-y)**2 for x,y in zip(T[v[0]],T[v[1]])))
                missing={(Q(u,4),Q(v,4)) for u,v in (divmod(o,5) for o in range(25) if o not in S) if u in [0,4] or v in [0,4]}
                for j,t in enumerate(T):
                    if t in missing and depth>=3:
                        # For a positive quadratic tangent cone, resolve angles at its vertex.
                        if ids[i][j]>=n-2:
                            a,b=[w for w in range(3) if w!=j]
                            break
                q=middle(T[a],T[b])
                L=[]
                for k in (a,b):
                    U=list(T);U[k]=q
                    h=solve(U,depth+1)
                    if h is False:return False
                    L.append(h)
                return dict(cut=[a,b],children=L)
            R.append(d)
        return dict(proof=R)
    G=[]
    for z in [0,1]:
        d=Q(z);t=solve([(d,d),(1-d,d),(d,1-d)],0)
        if not t:return False
        G.append(t)
    return G
if __name__=='__main__':
    for r in json.loads((root/'lower.json').read_bytes())['survive'][:2]:
        S=sorted(set(range(25))-set(r))
        for n in [4]:
            G=fan(S,n)
            if G:
                print('found',n,S)
                (root/'fan.json').write_text(json.dumps(dict(S=S,n=n,G=G),default=str,separators=(',',':')),encoding='ascii')
                sys.exit()
