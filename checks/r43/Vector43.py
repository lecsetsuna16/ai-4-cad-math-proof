"""All coupled sources indexed by finite coordinate modes and ONE continuous group weight.
Search certificates with rational patch subdivision. Does not inspect the held-out reply."""
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
from math import comb,isqrt
import json
if not __debug__:raise RuntimeError
def read():return json.loads(Path('VectorInput43.json').read_bytes())
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,t):return tuple(x*t for x in a)
def s2(v):return sum(x*x for x in v)
def polars(t,a,w):
    m,n=[tuple(map(F,y))for y in t['frame']]
    M=[(i,j)for i,j in t['order']];Y=[]
    for i in range(4):
        z=[]
        for j in range(4):
            v=(i,j)in M;d=F(1)if v else w
            c=mul(m,F(t['base'])*d)
            if v:
                k=M.index((i,j));c=add(c,mul(add(m,mul(n,t['signs'][k]*F(t['cross']))),a[k]))
            z.append(c+(d,))
        Y.append(z)
    return Y
def values(t,a,p,w):
    u,v=p
    W=F(0);h=(0,0,0);Y=polars(t,a,w)
    for i,j in product(range(4),repeat=2):
        b=comb(3,i)*u**i*(1-u)**(3-i)*comb(3,j)*v**j*(1-v)**(3-j)
        q=Y[i][j];W+=b*q[3];h=add(h,mul(q[:3],b))
    return mul(h,1/W)
def fullnet(t,a,w):
    # D = w + (1-w)*9 u(1-u) v(1-v). Multiply by a known bilinear surface.
    D=[F(0),F(2,3),F(2,3),F(0)]
    E=[F(0),F(0),F(2,3),F(0)]
    A=polars(t,a,w);h=[]
    for i,j in product(range(4),repeat=2):
        f=F(9,4)*(1-w);l=w+f*D[i]*D[j]
        assert A[i][j][3]==l
        ref=(4*(w*F(i,3)+f*E[i]*D[j]),2*(w*F(j,3)+f*D[i]*E[j]),
             F(2,25)*(w*F(i*j,9)+f*E[i]*E[j]))
        h.append(add(ref,mul(A[i][j],F(1,1000)))+(l,))
    return h
def half(v):
    L=[];R=[]
    while v:
        L.append(v[0]);R.append(v[-1])
        v=[mul(add(a,b),F(1,2))for a,b in zip(v,v[1:])]
    return L,R[::-1]
def sub(Y):
    for i in range(2):
        X=[half(list(row))[i]for row in zip(*Y)]
        for j in range(2):
            yield [half(list(row))[j]for row in zip(*X)]
def legal(t,x,y):
    return all((x-F(p))**2+(y-F(q))**2>=F(r)**2 for p,q,r in t['trimDisks'])
def upper(L,R):
    return max(s2(q[:3])/q[3]**2 for y in [L,R]for row in y for q in row)
def prove(t,a,thr,closed):
    A,B=map(F,t['rim']);H=F(thr)**2;T=t['candidates']
    above=lambda x:x>=H if closed else x>H
    # propose a common site where both the endpoint amplitudes and monotonicity are certified
    if max(F(t['base'])+max(x,F(0))for x in a)>=F(thr)-F(1,2):
        P=[(F(i,T),F(j,T))for i,j in product(range(4,T-3),repeat=2)]
        # Order by a projected value at the least favorable nominal endpoint.
        def score(p):
            x,y=p
            return x*(1-x)*y*(1-y)*sum(v*(x if i==2 else 1-x)*(y if j==2 else 1-y)
                for v,(i,j)in zip(a,t['order']))
        for k,p in enumerate(sorted(P,key=score,reverse=True)[:12]):
            if legal(t,*p) and score(p)>0:
                v=values(t,a,p,B);l=s2(v)
                if above(l):return dict(state='over',at=p,sq=l,rank=k)
    stack=[('',polars(t,a,A),polars(t,a,B))];leaves=[];mx=0
    while stack:
        tag,L,R=stack.pop()
        z=upper(L,R)
        if not above(z):
            leaves.append(tag);mx=max(mx,z);continue
        if len(tag)>=t['treeDepth']:return dict(state='unknown',path=tag)
        for j,(X,Y)in enumerate(zip(sub(L),sub(R))):stack.append((tag+str(j),X,Y))
    return dict(state='below',leaves=leaves,sq=mx)
def run():
    t=read();rows=[]
    for i,a in enumerate(product(*(list(map(F,s))for s in t['modes']))):
        f=[prove(t,a,h,j==2)for j,h in enumerate(t['thresholds'])]
        rows.append(dict(id=i,key=a,proof=f))
    for j,r in enumerate(t['thresholds']):
        from collections import Counter
        print('boundary',r,Counter(k['proof'][j]['state']for k in rows))
    print('exceptions or undecided',[(r['id'],r['key'],r['proof'][1]['state'])for r in rows if r['proof'][1]['state']=='unknown'])
    Path('Vector43.json').write_text(json.dumps(rows,default=str,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
