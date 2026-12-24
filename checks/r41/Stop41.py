"""A receiver using only the fixed certificate and returned codes. No unobserved replies."""
import json,sys
from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
if not __debug__:raise RuntimeError
def plans():
    return {r['case']:r for r in json.loads(Path('Ring41.json').read_bytes())['menu']}
def decide(w,r):
    pr=w['proof'];P=pr['points']
    if len(r)>len(P)or any(x not in range(63) for x in r):return 'check input: mandatory address'
    if len(r)<len(P):return dict(next_uv=P[len(r)],denominator=2**w['level'])
    a=sorted(r)
    if 'upper_good'in pr:
        lo=any(all(x<=y for x,y in zip(a,row))for row in pr['upper_good'])
        hi=any(all(x>=y for x,y in zip(a,row))for row in pr['lower_bad'])
    else:
        lo=max(r)<=pr['good_max'];hi=max(r)>=pr['bad_min']
    assert not (lo and hi)
    # For honest replies and the specified promise. Not a general consistency oracle.
    return 'pass'if lo else ('reject'if hi else 'check contract')
def examples():
    out=[];P=plans()
    for k,M in P.items():
        b=M['level'];n=2**b;w=F(M['max_slot']);e=F(M['eta'])
        for bad in [False,True]:
            g=(1-64*w*w)**3;u=F(259,81) if bad else 1/g-1
            for dz in [-e,0,e]:
                r=[];path=[]
                for j in range(M['asks']):
                    z=decide(M,r)
                    i,l=z['next_uv'];s=F(i*4,n)+e
                    t=F(l*4,n)-1+dz-F(9,8)
                    G=max(0,1-16*s*s)**3*max(0,1-64*t*t)**3
                    v=2+5*u*G/(1+(u-1)*G)
                    ans=round(v*5+(-1 if bad else 1)*F(1,2))
                    path.append([z,ans]);r.append(ans)
                label=decide(M,r);assert label==('reject' if bad else 'pass')
                out.append(dict(case=k,path=path,decision=label,
                      evaluator=dict(weight=str(u),half_slot=str(F(1,16)if bad else w),
                               shift=[str(e),str(dz)],local_sign=(-1 if bad else 1))))
    return out
def disks():
    # Exact four-center subproblem. Three-state compression is sufficient:
    # a detected peak forces rejection. Each retained component contributes one bit.
    T=[]
    for m in (0,2):
        for x in range(4):
            t=[None]*4;t[m]=x%2;t[m+1]=x//2
            T.append((tuple(t),int(x>0)))
    def done(J):return len({T[i][1]for i in J})==1
    def split(J,P):return {tuple(T[i][0][k]for k in P)for i in J}
    @lru_cache(None)
    def f(J,P):
        if done(J):return 0
        return 1+min(max(f(tuple(i for i in J if T[i][0][k]==r),tuple(t for t in P if t!=k))
                for r, in split(J,[k]))for k in P)
    I=tuple(range(8));Q=tuple(range(4));a=f(I,Q)
    b=min(len(S)for n in range(5)for S in combinations(Q,n)if all(
        done([i for i in I if tuple(T[i][0][k]for k in S)==t]) for t in split(I,S)))
    assert (a,b)==(3,4);return dict(adaptive=a,fixed=b)
def run():
    tr=examples();data=dict(traces=tr,disks=disks())
    Path('Replay41.json').write_text(json.dumps(data,indent=1),encoding='utf8')
    print(len(tr),'test paths',data['disks'])
if __name__=='__main__':
    if len(sys.argv)>1:print(decide(plans()[sys.argv[1]],list(map(int,sys.argv[2:]))))
    else:run()
