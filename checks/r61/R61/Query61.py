"""Evaluate a *subsequently specified* rational point from the one fixed table.
The selection mode reads neither an unknown control net nor any future question.
"""
from fractions import Fraction as F
from pathlib import Path
from math import comb
import json,sys
def model(q,relaxed=False):
    name='best101' if relaxed and q==3 else {2:'base/fan',3:'blend3',4:'blend4'}.get(q,f'extra{q}')
    if q not in range(2,8) or relaxed and q!=3:raise ValueError('no exact list shipped')
    return json.loads((Path(__file__).parent/(name+'.json')).read_bytes())
def select(q,relaxed=False):return model(q,relaxed)['S']
def weights(q,u,v,relaxed=False):
    n=q+2;u=F(u);v=F(v)
    if min(u,v)<0 or max(u,v)>1:raise ValueError('out of domain')
    d=model(q,relaxed);rev=u+v>1
    if rev:u,v=1-u,1-v
    T=d['G' if q==2 else 'trees'][int(rev)]
    w=[1-u-v,u,v] if q==2 else [u,v,1-u-v]
    while isinstance(T,list) or 'cut' in T:
        if not isinstance(T,list):T=[*T['cut'],*T['children']]
        i,j=T[:2];s=F(T[4]) if len(T)==5 else F(1,2)
        a,b=w[i],w[j]
        if b*(1-s)>=s*a:
            w[i],w[j]=a/(1-s),b-s*a/(1-s);T=T[2]
        else:
            w[j],w[i]=b/s,a-(1-s)*b/s;T=T[3]
        assert min(w)>=0 and sum(w)==1
    Y={i:F(0) for i in d['S']}
    for r,(i,j) in zip(T['proof' if q==2 else 'weights'],((i,j) for i in range(n+1) for j in range(n-i+1)),strict=True):
        c=comb(n,i)*comb(n-i,j)*w[0]**i*w[1]**j*w[2]**(n-i-j)
        for h,z in r:Y[h]+=c*F(z)
    assert sum(Y.values())==1 and sum(map(abs,Y.values()))<=(F(101,100) if relaxed else 1)
    return Y
def estimate(q,u,v,answers,relaxed=False):
    c=weights(q,u,v,relaxed)
    return sum(c[k]*F(a) for k,a in zip(c,answers,strict=True))
if __name__=='__main__':
    q=int(sys.argv[1]);relaxed='--relax' in sys.argv
    print('row ids',select(q,relaxed))
    if len(sys.argv)>3:
        c=weights(q,sys.argv[2],sys.argv[3],relaxed)
        print({i:str(w) for i,w in c.items() if w})
        print('l1',sum(map(abs,c.values())))
