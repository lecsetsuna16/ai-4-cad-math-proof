"""Independent certificate portfolios. Compare the hindsight lower bound
with the stronger two-trajectory bound, not an online policy selector."""
from Policy37 import *
from Drift37 import build_cont
import csv

def portfolios(m,cap):
    N=len(m.worlds)
    # D[q][x] is a bit mask of different answers on action q.
    D=[[m.all^m.parts[j][r]for r in a.responses]for j,a in enumerate(m.actions)]
    avail=[0 for _ in D];joint=[0]*N;h=[None]*N;R=[]
    # All canonical static proofs through cap, including proofs that spend
    # on redundant tests. Same-field prefix and suffix collapse to one.
    tiers=[[]for _ in range(cap+1)]
    def scan(V,S,l,i,T):
        if V:
            for x in S:
                if m.stop(x):tiers[l].append((V,x))
        for j in range(i,len(D)):
            a=m.actions[j];k=l+a.cost
            if k>cap or a.field>=0 and a.field in T:continue
            U=[u&v for u in S for v in m.parts[j].values()if u&v]
            Z=(j,)
            if a.depth==2:
                Z+=(m.names.index(a.name[0]+'1'),)
            scan(V+Z,U,k,j+1,T|{a.field})
    scan((),[m.all],0,0,set())
    for b in range(cap+1):
        for V,S in tiers[b]:
            for j in V:avail[j]|=S
            x=S
            while x:
                k=x&-x;i=k.bit_length()-1;x-=k
                if h[i]==None:h[i]=b
                joint[i]|=S
        unavailable=0;miss=0;witness=None;labels=[]
        for i in range(N):
            if h[i]==None:unavailable+=1;continue
            S=m.all^joint[i]
            for j,A in enumerate(avail):
                if (A>>i)&1:S&=~(D[j][i]&A)
            S&=~((1<<(i+1))-1)
            if S and witness==None:
                k=(S&-S).bit_length()-1
                witness=[m.worlds[i],m.worlds[k]]
                labels=[m.labels[i],m.labels[k]]
            miss+=S.bit_count()
        if not unavailable:
            R.append(dict(price=b,blocked_pairs=miss,example=witness,labels=labels,
                  common_starts=[m.names[j]for j,x in enumerate(avail) if x==m.all]))
    assert all(u!=None for u in h) and not R[-1]['blocked_pairs']
    return dict(hindsight=sorted(Counter(h).items()),max_shortest=max(h),
       split_bound=next(a['price']for a in R if not a['blocked_pairs']),budgets=R)
def main():
    s=read('Shell37.json');r={}
    for name,m,b in [('orig',compile_model(read('Base37.json')),4),('band',compile_model(s),6),
       ('small',build_cont(s,F('0.41'))[0],5),('medium',build_cont(s,F('.45'))[0],8),
       ('large',build_cont(s,F('1'))[0],8)]:
        p=portfolios(m,b);print(name,p);r[name]=p
    save('FirstSplit37.json',r)
if __name__=='__main__':main()
