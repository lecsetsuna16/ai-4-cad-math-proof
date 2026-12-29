from math import comb
from fractions import Fraction as F
from pathlib import Path
import json,sys
def matrix(p,q):
    n=p+q
    def c(n,k):return comb(n,k) if 0<=k<=n else 0
    A=[[c(i,a)*c(j,b)*c(n-i-j,p-a-j+b) for a in range(p+1) for b in range(q+1)]
            for i in range(n+1) for j in range(n-i+1)]
    M=[tuple(t) for t in A]+[tuple(t[::-1]) for t in A]
    assert all(sum(r)==comb(n,p) for r in M)
    return M
for p,q in [(3,3),(7,5),(10,10)]:
    M=matrix(p,q); j={}; reps=[]
    for i,t in enumerate(M):
        k=j.setdefault(t,i);reps.append(k)
    print('degree',p,q,'rows',len(M),'unique',len(set(reps)),'max control',len(M[0]))
