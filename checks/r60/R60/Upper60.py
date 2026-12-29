from Explore60 import *
def bi(a,b,i,n):
    den=n*(n-1)
    W=Q(i,n)
    Z=Q(i*(i-1),den)
    x=a+(b-a)*W;t=a*a+2*a*(b-a)*W+(b-a)**2*Z
    return (1-2*x+t,2*(x-t),t)
def exact(J,r):
    M=[[Q(R[k][j]) for k in J]+[6*r[j]] for j in range(9)]
    for j in range(len(J)):
        i=next(i for i in range(j,9) if M[i][j])
        M[j],M[i]=M[i],M[j];M[j]=[x/M[j][j] for x in M[j]]
        for i in range(9):
            if i!=j and M[i][j]:M[i]=[x-M[i][j]*y for x,y in zip(M[i],M[j])]
    assert all(not v[-1] for v in M[len(J):])
    return [(k,M[j][-1]) for j,k in enumerate(J) if M[j][-1]]
def prove(S,n,depth=5):
    @lru_cache(None)
    def express(row0):
        d=linprog(np.ones(len(S)),A_eq=A[S].T,b_eq=list(map(float,row0)),bounds=(0,None))
        if not d.success:return None
        try:z=exact([i for i,x in zip(S,d.x) if x>1e-9],row0)
        except (AssertionError,StopIteration):return None
        return z if all(w>0 for i,w in z) else None
    def square(i,j,m):
        rep=[]
        for a,b in product(range(n+1),repeat=2):
            x=bi(Q(i,m),Q(i+1,m),a,n);y=bi(Q(j,m),Q(j+1,m),b,n)
            v=tuple(h*l for h in x for l in y)
            r=express(v)
            if r is None:
                if m>=2**depth:
                    print('first failure',i,j,m,a,b,n,flush=True)
                    return None
                out=[]
                for u,t in product([0,1],repeat=2):
                    w=square(2*i+u,2*j+t,2*m)
                    if w is None:return None
                    out+=w
                return out
            rep.append(r)
        return [[i,j,m,rep]]
    return square(0,0,1)
if __name__=='__main__':
    C=json.loads((root/'lower.json').read_bytes())
    for r in C['survive']:
        S=sorted(set(range(25))-set(r))
        for n in [2,3,4,6]:
            G=prove(S,n)
            if G:
                print('cert',S,n,len(G))
                (root/'upper.json').write_text(json.dumps(dict(S=S,n=n,G=G),default=str,separators=(',',':')),encoding='ascii')
                sys.exit()
