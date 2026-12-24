"""Additional instrument only. One distance of the REGISTERED pair, not a pole disclosure."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
from Vector43 import read,prove,legal,values,s2
if not __debug__:raise RuntimeError
def polytope(a,l,h,cut):
    ans=set()
    for p in product(*zip(l,h)):
        f=cut-sum(v*t for v,t in zip(a,p))
        if f>=0:ans.add(tuple(p))
        for i,v in enumerate(a):
            if v and l[i]<=p[i]+f/v<=h[i]:
                r=list(p);r[i]+=f/v;ans.add(tuple(r))
    return sorted(ans)
def run():
    t=read();h=[max(map(F,s))for s in t['modes']];l=[min(map(F,s))for s in t['modes']]
    attempts=[]
    for b in (0,1):
        n=2**b
        for i,j in product(range(n+1),repeat=2):
            x,y=F(i,n),F(j,n)
            if not legal(t,x,y)or (b and i%2==j%2==0):continue
            v=[9*x*(1-x)*y*(1-y)*(x if k==2 else 1-x)*(y if r==2 else 1-y)for k,r in t['order']]
            K=polytope(v,l,h,F(9,5));V=[]
            for a in K:
                cert=prove(t,a,'11/2',True)
                if cert['state']!='below':break
                V.append([a,cert])
            attempts.append(dict(b=b,index=[i,j],vertices=len(K),certified=len(V)))
            if len(K)==len(V):
                assert V
                out=dict(attempts=attempts,coeff=v,proofs=V)
                Path('Probe43.json').write_text(json.dumps(out,default=str,separators=(',',':')),encoding='utf8')
                print('sufficient',attempts[-1],'number of attempted sites',len(attempts),'max vertex squared',max(k[1]['sq']for k in V))
                return
    raise RuntimeError
if __name__=='__main__':run()
