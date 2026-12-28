"""Exact audit with direct inverse quantization, integer comparisons and strategy lower certificates."""
import json,gzip
from fractions import Fraction as F
from pathlib import Path
from itertools import product
def unit(x):
    h,w,r=map(F,x)
    X=h/8;Y=63*w-47;Z=63*r-15
    assert 0<=X<=1 and 0<=Y<1 and 0<=Z<1
    assert 63*w//1==47 and 63*r//1==15 and (63*(h+1496)/3000)//1==31
    return (X,Y,Z),128*w/((w+r)*(24-h))
def checkpair(p,n,depth,state=None):
    c=[]
    for v in p:
        y,m=unit(v)
        c.append((tuple(min((z*(1<<k))//1,2**k-1)for z,k in zip(y,depth)),m))
    assert c[0][0]==c[1][0] and c[0][1]<=5-F(1,n)<5+F(1,n)<=c[1][1]
    if state is not None:assert state==c[0][0]
def interval(d,x):
    i,j,k=d;a,b,c=x
    w=47*(1<<j)+b;r=15*(1<<k)+c;A=16*(1<<i);B=3*(1<<i)-a
    return (A*w*(1<<k),B*(w*(1<<k)+(r+1)*(1<<j)),A*(w+1)*(1<<k),(B-1)*((w+1)*(1<<k)+r*(1<<j)))
def bump(d,x,i,b):
    return tuple(j+(k==i)for k,j in enumerate(d)),tuple(j if k!=i else 2*j+b for k,j in enumerate(x))
def plans(n):
    for i in range(n+1):
        for j in range(n+1-i):yield i,j,n-i-j
def threshold(n,d,full=True):
    for x in product(*(range(1<<i)for i in d)):
        a,b,c,f=interval(d,x)
        if n*a<(5*n-1)*b and n*c>(5*n+1)*f:return False
    return True
def width(n,d):
    a0,b0=0,1
    # For all weight and knot cells the diameter increases with the h interval's origin.
    for j,k in product(range(1<<d[1]),range(1<<d[2])):
        a,b,c,f=interval(d,(2**d[0]-1,j,k))
        y,z=c*b-a*f,b*f
        if y*n>2*z:return
        if y*b0>a0*z:a0,b0=y,z
    return F(a0,b0)
def run():
    L=json.loads(gzip.decompress(Path('Bits46.json.gz').read_bytes()))
    assert [r['n']for r in L]==[10,20,40,100]
    def pure(t):return None if isinstance(t,str)else [t[0],pure(t[1]),pure(t[2])]
    assert json.loads(Path('Protocol46.json').read_bytes())=={str(r['n']):pure(r['tree'])for r in L}
    for row in L:
        n=row['n'];D=row['depth'];m=row['adaptive'];R=row['lower'];U=row['errorDepth']
        assert row['plans']==[list(d)for d in plans(D)if threshold(n,d)] and row['plans']
        for d,p in zip(plans(D-1),row['conflicts'],strict=True):checkpair(p,n,d)
        seen={};cnt=[0,0,0];mx=0
        def upper(T,d,x):
            nonlocal mx
            assert sum(d)<=m
            if type(T)==str:
                a,b,c,f=interval(d,x)
                good=n*a<(5*n-1)*b;bad=n*c>(5*n+1)*f
                assert not(good and bad)
                assert T==('pass' if good else 'fail' if bad else 'excluded')
                cnt[['pass','fail','excluded'].index(T)]+=1
                mx=max(mx,sum(d));return
            assert len(T)==3 and T[0]in range(3)
            for k in range(2):upper(T[k+1],*bump(d,x,T[0],k))
        def lower(j,d,x):
            if j in seen:
                assert seen[j]==(d,x);return
            assert 0<=j<len(R)
            seen[j]=(d,x)
            if sum(d)==m-1:
                checkpair(R[j],n,d,x);return
            assert len(R[j])==3
            for i,(b,q)in enumerate(R[j]):
                assert 0<=q<j and b in [0,1]
                lower(q,*bump(d,x,i,b))
        zero=(0,0,0);upper(row['tree'],zero,zero);lower(len(R)-1,zero,zero)
        assert len(R)==len(seen)and mx==m
        assert not any(width(n,d) for d in plans(U-1))
        assert row['errorPlans']==[[list(d),str(w)]for d in plans(U)if(w:=width(n,d))] and row['errorPlans']
        print('n',n,'classification fixed,adaptive',D,m,'root',row['tree'][0], 'leaves',cnt,'DAG',len(R),'accuracy fixed',U)
if __name__=='__main__':run()
