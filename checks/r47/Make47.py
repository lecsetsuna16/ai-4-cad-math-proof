"""Offline simulator. The only parameters passed to Shape47 are public mode and paid replies."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from functools import cache
import json,csv
from Shape47 import action,cross
if not __debug__:raise ValueError('enable assertions')
def fields(x,y,z):
    return {'x':x,'y':y,'z':z,'a':(x+y)/2,'b':(1-x+z)/2,'c':x}
def net(point,kind='switch'):
    x,y,z=point
    parts=[x+y-F(5,3),z-x-F(2,3)]
    def val(i,j):
        if kind=='cross':return 3+x+y+3*x*y if i+j==0 else 3
        return 5+parts[0] if i+j==0 else 5+parts[1] if i+j==4 else 2+x
    return [[F(2*i),F(j),F(i*j,50)+F(val(i,j))/1000,
             (F(3,4)if i==1 else F(1))*(F(5,4)if j==1 else F(1))]
             for i,j in product(range(3),repeat=2)]
def bit(t,n):return min(2**n-1,(t*2**n)//1)%2
def replay(p,kind,m=5):
    x,y,z=p
    if kind=='switch':h=5+max(x+y-F(5,3),z-x-F(2,3));g=F(3,4*2**m)
    else:h=3+x+y+3*x*y;g=F(15,16)
    assert abs(h-5)>=g and all(0<=v<=1 for v in p)
    modes=product(('design','poles'),('fixed','adaptive')) if kind=='switch' else [('cross','adaptive')]
    history=[]
    for it,mode in modes:
        a=fields(*p);asked='';seen=''
        while True:
            req=action(m,it,mode,seen)if kind=='switch'else cross(seen)
            if req in ('pass','reject','excluded'):break
            asked+=req;seen+=str(bit(a[req],asked.count(req)))
        assert req==('pass'if h<5 else 'reject')
        history.append([it,mode,asked,seen,req])
    return dict(point=p,kind=kind,m=m if kind=='switch'else None,grid=net(p,kind),peak=h,margin=g,paths=history)
def pairs(m):
    d=F(1,2**m);v=F(5,6);t=2*v;g=3*d/4
    p=(2*(v//(2*d))+1)*d
    R=[]
    def add(k,f):
        P=[replay(f(s), 'switch', m)for s in (-1,1)]
        W=[fields(*a['point']) for a in P]
        label='xyz'if k in 'xyz'else 'abc'
        assert all(W[0][j]==W[1][j]for j in label if j!=k)
        assert all(bit(W[0][k],r)==bit(W[1][k],r)for r in range(1,m))
        assert [a['peak']for a in P]==[5-g,5+g]
        R.append(dict(axis=k,records=P))
    add('x',lambda s:(p+s*g,t-p,F(0)))
    add('y',lambda s:(t-p,p+s*g,F(0)))
    add('z',lambda s:(1-(t-p),F(0),p+s*g))
    add('a',lambda s:(v,v+s*g,F(0)))
    add('b',lambda s:(1-v,F(0),v+s*g))
    return R
def rect(u,i):return F(u,2**i),F(u+1,2**i)
def risk(i,u,j,v):
    a,b=rect(u,i);c,d=rect(v,j)
    def peak(x,y):return 3+x+y+3*x*y
    return max(0,min(5-peak(a,c),peak(b,d)-5))
def benchmark():
    @cache
    def dp(i,u,j,v,n):
        if n==0:return risk(i,u,j,v)
        return min(max(dp(i+1,2*u+s,j,v,n-1)for s in (0,1)),
                   max(dp(i,u,j+1,2*v+s,n-1)for s in (0,1)))
    D=[]
    for n in range(5):
        dis=[]
        for i in range(n+1):
            j=n-i
            dis.append(max(risk(i,u,j,v)for u in range(2**i)for v in range(2**j)))
        D.append([n,dp(0,0,0,0,n),dis])
    def witness(d):
        X,Y=d
        for u in range(2**X):
            for v in range(2**Y):
                if risk(X,u,Y,v)>F(15,16):
                    x,X1=rect(u,X);y,Y1=rect(v,Y)
                    return [replay(p,'cross')for p in [(x,y,F(0)),(X1-F(1,4096),Y1-F(1,4096),F(0))]]
    W=[witness((i,3-i))for i in range(4)];assert all(W)
    return D,W
def run():
    D,W=benchmark();print('cross',D)
    P={str(m):pairs(m)for m in (3,5,9)}
    out=dict(crossRisks=D,crossPairs=W,axisPairs=P)
    Path('Panels47.json').write_text(json.dumps(out,default=str,separators=(',',':'))+'\n')
    with open('Price47.csv','w',newline='')as f:
        L=csv.writer(f)
        L.writerow(['m','gamma_um','fields','policy','reply_bits','synchronous_batches','per_bit_request_and_reply_bits','separate_batched_reply_bytes'])
        for m in (3,5,9):
            for it,mode,n in [('design','fixed',3*m),('design','adaptive',2*m),('poles','fixed',2*m),('poles','adaptive',m+1)]:
                r=1 if mode=='fixed'else 2
                z=(n+7)//8 if r==1 else ((m+7)//8+(m+7)//8 if it=='design'else 1+(m+7)//8)
                L.writerow([m,F(3,4*2**m),it,mode,n,r,3*n,z])
    print('axis pairs',sum(map(len,P.values())),'cross pairs',len(W))
if __name__=='__main__':run()
