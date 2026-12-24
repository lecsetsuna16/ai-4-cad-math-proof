from Fine44 import *
def symmetric(n,t):
    M=grid(n);G=[[(x,y),(y,x)] if x!=y else [(x,y)]for x,y in M if x<=y]
    J=[list(map(row,k)) for k in G];C={};sels=[]
    def msk(z):
        return sum(1<<i for i,v in enumerate(J)if any(slack(z,r)<0 for r in v))
    def add(z):
        # avoid answers too close to equality
        A=msk(z);C[A]=z
    for k in range(100):
        cuts=prune(C)
        if cuts and not cuts[0]:return
        T=sorted(mincover(cuts))
        if len(T)>3:
            D=[i for i,r in enumerate(G) if len(r)==1]
            keep=[]
            for i in D:
                X=mincover([c for c in cuts if not c>>i&1])
                if len(X)<=3:keep=[i]+X;break
            if not keep:print('no symmetric 7',k,flush=True);return
            T=keep
        R=[r for i in T for r in J[i]];V=vertices(H,R)
        bad=[z for z in V if rad(z,1,t)>0 and all(slack(z,r)>=0 for r in R)]
        if not bad:
            return [y for i in T for y in G[i]],max(scale(z)for z in V if all(slack(z,r)>=0 for r in R)),k
        for z in bad:add(z)
    print('unresolved')
def run():
    import CheckFree44 as checker
    C=checker.read('Explore')['witness']
    full=checker.masks(C);L=[]
    for u in sorted(full,key=lambda x:(-x.bit_count(),x)):
        if not any(not u&~v for v in L):L.append(u)
    used=2**len(C)-1
    assert checker.impossible(L,used,False)
    for j in range(6,len(C)):
        if checker.impossible(L,used^(1<<j),False):used^=1<<j
    V=[C[j]for j in bits(used)]
    print('continuous compressed to',len(V),'sources',flush=True)
    Q,k,r=symmetric(64,100)
    print('upper',Q,k,'rounds',r+1)
    Path('Free44.json').write_text(json.dumps(dict(upper=Q,ceil=k,lower=V),default=str,indent=1))
if __name__=='__main__':run()
