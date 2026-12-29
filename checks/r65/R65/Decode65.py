"""Direct decoder for the 154-row bi-degree (6,6) table."""
from pathlib import Path
import json,sys
from fractions import Fraction as Q
from math import comb
home=Path(__file__).resolve().parent
def short_ids():
    return json.loads((home/'cover6.json').read_bytes())['S']
def short(u,v):
    n=12;u=Q(u);v=Q(v)
    assert 0<=u<=1 and 0<=v<=1
    rev=u+v>1
    if rev:u,v=1-u,1-v
    obj=json.loads((home/'cover6.json').read_bytes())
    node=obj['trees'][int(rev)];p=[u,v,1-u-v]
    while type(node)==list:
        a,b=node[:2];r=Q(node[4]) if len(node)==5 else Q(1,2)
        if p[b]*(1-r)>=p[a]*r:
            p[a]/=(1-r);p[b]-=p[a]*r;node=node[2]
        else:
            p[b]/=r;p[a]-=p[b]*(1-r);node=node[3]
    W=dict.fromkeys(obj['S'],Q(0));rows=iter(node['weights'])
    for i in range(13):
        for j in range(13-i):
            f=comb(n,i)*comb(n-i,j)*p[0]**i*p[1]**j*p[2]**(n-i-j)
            for k,y in next(rows):W[k]+=f*Q(y)
    assert min(W.values())>=0 and sum(W.values())==1
    return W
if __name__=='__main__':
    print('read first',short_ids())
    if len(sys.argv)==3:
        W=short(*sys.argv[1:])
        print('exact mixture',{k:str(t) for k,t in W.items() if t})
