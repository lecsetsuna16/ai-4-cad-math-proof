"""Find a small-budget proposal, requiring simultaneous signed inequalities."""
from Seek61 import *
def find():
    R=matrix(3);F=set();C={}
    A=np.array(R)/10
    def separate(S,pts):
        T=A[sorted(S)]
        B=np.vstack([T,-T])
        for x,y,l in pts:
            v=value(3,x,y,l)
            a=linprog(-np.array(v,float)/l**5,B,np.ones(len(B)),bounds=(-100,100))
            if -a.fun>1.01000001:
                w=[int(round(t*10**9)) for t in a.x]
                u=10*100*sum(r*s for r,s in zip(w,v))
                K=frozenset(k for k,row in enumerate(R) if 101*abs(sum(r*s for r,s in zip(row,w)))*l**5>=u)
                assert K and not K&S
                C[K]=[x,y,l,w];C[frozenset(35-i for i in K)]=[l-x,l-y,l,w[::-1]]
                return True
        return False
    I=set(range(36));U=[(x,y,l) for l in [5,8,12] for x,y in product(range(l+1),repeat=2)]
    for i in range(18):separate(I-{i},U)
    F={next(iter(k)) for k in C if len(k)==1}
    print('forced',len(F),sorted(I-F),flush=True)
    for n in range(len(F),29):
        G=[]
        for p in combinations(sorted(I-F),n-len(F)):
            S=F|set(p)
            if all(S&k for k in C) and not separate(S,U):
                G.append(sorted(S))
                if len(G)==8:break
        if G:
            print('lower',n,'proposals',len(G),len(C))
            print(G[0])
            (root/'cuts101.json').write_text(json.dumps(dict(cuts=list(C.values()),proposals=G)),encoding='ascii')
            break
if __name__=='__main__':find()
