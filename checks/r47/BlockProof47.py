"""Offline construction for product and max families, with interval tests over entire leaves."""
from Blocks47 import decide
from itertools import product
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from math import prod
import json,csv
def poles(P,obj):
    r=len(P)
    def G(x):return x[0]+x[1]-1
    def residual(i,j):
        if i%2 and j==0:return 2+P[i//2][0]
        if i%2 and j==2:return 2+sum(P[i//2])/2
        if obj=='max'and not i%2 and i<2*r and j==0:return 5+G(P[i//2])
        if obj=='product' and not i+j:return 5+prod(G(x)for x in P)
        return F(2)
    return [[F(i),F(j),F(i*j,100)+F(residual(i,j))/1000,
            (F(3,4)if i%2 else F(1))*(F(5,4)if j==1 else F(1))]for i,j in product(range(2*r+1),range(3))]
def replay(P,m,obj):
    r=len(P);C=poles(P,obj);R={};samples=[]
    H=[]
    for i,j in product(range(2*r+1),range(3)):
        x,y,z,w=C[3*i+j];v=1000*(z-x*y/100)
        assert w>0 and v>0
        H.append(v)
        if i%2 and j==2:R['P_%d_2'%i]=v-2
    for i,(x,y) in enumerate(P):
        R['x'+str(i)]=x;R['y'+str(i)]=y
        assert 2*R['P_%d_2'%(2*i+1)]-x==y
    t=[x+y-1 for x,y in P]
    g=prod(t)if obj=='product'else max(t)
    assert max(H)==5+g==max(H[6*i]for i in range(r))
    assert abs(g)>=F(1,2**m)
    # All internal knots have multiplicity 2; (j/r,0) at the beginning of each span.
    for j in range(r):
        assert all((F(j,r)-F(2*k+1,2*r))**2+F(1,4)>F(1,64*r*r)for k in range(r))
    for mode in ('fixed','adaptive','poles'):
        a='';K=[]
        while True:
            s,q=decide(r,m,obj,mode,a)
            if s=='stop':break
            K.append(q);b=2**K.count(q)
            a+=str(min(b-1,int(b*R[q]))%2)
            assert len(a)<=2*m*r
        assert q==('pass'if g<0 else 'reject')
        bound=r if mode=='poles'else 2*m*r if mode=='fixed'or obj=='max'else 2*(m+r-1)
        assert len(a)<=bound
        samples.append([mode,K,a,q])
    return dict(grid=C,source=P,r=r,m=m,objective=obj,peak=5+g,history=samples)
def run():
    vals=[]
    for r,m in [(2,3),(2,5),(3,5),(5,9)]:
        d=F(1,2**m)
        for obj in ('product','max'):
            e=[(F(0),F(0))]*r
            for k in range(2*r):
                for i in [-1,1]:
                    P=list(e);A=(1-d+i*d,d)
                    P[k//2]=A[::1 if k%2==0 else -1]
                    vals.append(replay(P,m,obj))
            hard=[(F(1),F(1))]*(r-1)+[(1-d,F(0))] if obj=='product'else [(1-d,F(0))]*r
            s=replay(hard,m,obj)
            assert len(s['history'][1][2])==(2*(m+r-1)if obj=='product'else 2*m*r)
            vals.append(s)
    Path('Blocks47.json').write_text(json.dumps(vals,default=str,separators=(',',':'))+'\n')
    print('whole rational panels:',len(vals),'replays',3*len(vals))
if __name__=='__main__':run()
