"""Certify polynomial proposals by direct re-expansion, pivot checks and finite lower pairs."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from math import prod
import json
def polynomial(S):
    return [(tuple(map(int,N)),Q(A))for N,A in S.items()if Q(A)]
def val(P,x,j=-1):
    t=Q(0)
    for I,c in P:
        if j!=-1 and not I[j]:continue
        t+=c*(I[j]if j!=-1 else 1)*prod(y**(i-(j==k))for k,(i,y)in enumerate(zip(I,x)))
    return t
def expand(A,P):
    X={}
    for a,b in A.items():
        for c,d in P:
            key=tuple(x+y for x,y in zip(a,c,strict=True))
            X[key]=X.get(key,Q(0))+b*d
    return {k:v for k,v in X.items()if v}
def run():
    fields=json.loads(Path('Polys47.json').read_bytes());results=json.loads(Path('Supports47.json').read_bytes())
    assert set(fields)==set(results)
    Pairs=[];N=0
    for name,Y in fields.items():
        C=results[name]
        if C['status']!='certified':
            assert name in ['inactive','uncertain']
            print(name,'undecided:',C['status']);continue
        d=Y['dimension'];D=polynomial(Y['den']);A=polynomial(Y['poly'])
        assert min([sum(v if not any(a)else min(v,0)for a,v in D)])==Q(C['denLower'])>0
        K=Q(C['constant']);E={(0,)*d:K};cost=[0]*d;m=0
        P=[polynomial(r['f'])for r in C['factors']]
        for g,r in enumerate(C['factors']):
            U=P[g];t=r['multiplicity'];assert t>=1
            S=[i for i in range(d) if any(k[i]for k,c in U)]
            assert S==r['support'] and S and Q(r['lip'])==sum(sum(k)*abs(c)for k,c in U)
            assert Q(r['bound'])==sum(abs(c)for k,c in U)
            for it in range(t):E=expand(E,U)
            if r['kind']=='even':
                assert t%2==0;continue
            assert t%2==1
            x=list(map(Q,r['pivot']))
            assert len(x)==d and min(x)>0 and max(x)<1
            assert val(U,x)==0 and all(val(f,x)!=0 for j,f in enumerate(P)if j!=g)
            if r['kind']=='aligned':
                assert len(S)==1 and max(sum(k)for k,c in U)==1 and x[S[0]].denominator.bit_count()==1
                continue
            assert r['kind']=='moving'
            m=max(m,Q(len(S),t))
            for j in S:
                assert val(U,x,j) and x[j].denominator.bit_count()>1
                cost[j]=max(cost[j],Q(1,t))
                for b in [4,14]:
                    p=1<<b;lo,hi=x.copy(),x.copy()
                    lo[j]-=Q(1,2*p*x[j].denominator);hi[j]+=Q(1,2*p*x[j].denominator)
                    assert [int(k*p)for k in lo]==[int(k*p)for k in hi]
                    Y0=[val(A,y)/val(D,y)for y in (lo,hi)]
                    assert Y0[0]*Y0[1]<0
                    Pairs.append([name,g,j,b,lo,hi,Y0,min(map(abs,Y0))])
        assert E==dict(A)
        assert cost==list(map(Q,C['fields'])) and sum(cost)==Q(C['fixed'])and m==Q(C['adaptive'])
        N+=1
    Path('FactorWitness47.json').write_text(json.dumps(Pairs,default=str,separators=(',',':'))+'\n')
    print('certificates',N,'finite split examples',len(Pairs))
if __name__=='__main__':run()
