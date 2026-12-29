"""Floating search for separation cuts, followed by exact integer tests."""
from Study61 import *
import sys
if (root.parent.parent/'work'/'scipy20').is_dir():sys.path.append(str(root.parent.parent/'work'/'scipy20'))
import numpy as np
from scipy.optimize import linprog
def choose(n,j):return comb(n,j) if 0<=j<=n else 0
def matrix(q):
    n=q+2
    def d(i,j):
        if i+j>n:return d(n-i,n-j)[::-1]
        return [choose(i,a)*choose(j,b)*choose(n-i-j,2-a-j+b) for a,b in product(range(3),range(q+1))]
    return [d(i,j) for i,j in product(range(n+1),repeat=2)]
def value(q,x,y,l):
    return [comb(2,a)*x**a*(l-x)**(2-a)*comb(q,b)*y**b*(l-y)**(q-b) for a,b in product(range(3),range(q+1))]
def base(q):
    F,H=rails(q)
    F|={next(iter(g)) for g in H if len(g)==1}
    return {i*(q+3)+j for i,j in F},{frozenset(i*(q+3)+j for i,j in g) for g in H if not g&F}
def cuts(q,cap=40):
    R=matrix(q);n=q+2;h=comb(n,2)
    A=np.array(R)/h;I=set(range(len(R)));F,G=base(q)
    print('start',q,len(F),len(G),flush=True)
    W={};ns=0
    pts=[]
    def add(L):
        for l in L:
            for x,y in product(range(l+1),repeat=2):
                v=value(q,x,y,l);pts.append((x,y,l,v,np.array(v,float)/l**n))
    add([6,10])
    def separate(S):
        nonlocal ns
        B=A[sorted(S)];C=np.vstack((B,-B))
        for x,y,l,v,b in pts:
            ns+=1
            a=linprog(-b,C,np.ones(len(C)),bounds=(-100,100),method='highs-ds')
            if -a.fun>1.00000001:
                w=[int(round(t*10**10)) for t in a.x]
                u=h*sum(c*d for c,d in zip(v,w))
                K=frozenset(j for j,r in enumerate(R) if abs(sum(c*d for c,d in zip(w,r)))*l**n>=u)
                if K and not K&S and u>0:
                    W[K]=[x,y,l,w]
                    W[frozenset(len(R)-1-t for t in K)]=[l-x,l-y,l,w[::-1]]
                    return True
        return False
    for z in sorted(I-F):
        if frozenset([z]) not in W:separate(I-{z})
    print('singles',[(divmod(next(iter(w)),n+1)) for w in W if len(w)==1],flush=True)
    for m in range(len(F),len(R)+1):
        good=[]
        for P in combinations(sorted(I-F),m-len(F)):
            S=F|set(P)
            if all(g&S for g in G) and all(k&S for k in W) and not separate(S):
                good.append(sorted(S))
                if len(good)>=cap:break
        if good:
            D=dict(q=q,found=m,cuts=list(W.values()),proposals=good)
            (root/f'cuts{q}.json').write_text(json.dumps(D,separators=(',',':')),encoding='ascii')
            print('lower',m,'possible tables',len(good),'cuts',len(W),'LP attempts',ns)
            for s in good[:8]:print('omit',[divmod(k,n+1) for k in sorted(I-set(s))])
            return
if __name__=='__main__':
    for x in sys.argv[1:]:cuts(int(x))
