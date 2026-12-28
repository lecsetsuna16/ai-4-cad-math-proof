"""Scale-dependent common good panel and d forced alternatives. No gradient sampling."""
from fractions import Fraction as F
from pathlib import Path
import json
def wave(u):
    return sum(max(F(0),x-2*max(abs(t) for j,t in enumerate(u)if j!=i))
             -max(F(0),-x-2*max(abs(t) for j,t in enumerate(u)if j!=i)) for i,x in enumerate(u))
def proof(p,m):
    d=len(p);D=2**m;R=12*d
    s=[-1]+[1]*(d-1);V=[]
    def grid(x):return [int(a*D)for a in x]
    for j in range(d+1):
        h=F(1,2*D*(2*R**3)**j)
        # Closed offsets. Include a possible splitter on the left endpoint.
        bad=[]
        for i in range(d):
            u,v=sorted([D*(p[i]+s[i]*h),D*(p[i]+s[i]*h/R**3)])
            if -((-u)//1)<=v//1:bad.append(i)
        V.append(bad)
    assert all(sum(i in t for t in V)<=1 for i in range(d))
    n=V.index([]);h=F(1,2*D*(2*R**3)**n);g=h/(2*R**2)
    G=[p[0]-h/R,p[1]+h/R**2]+[x+h/R**3 for x in p[2:]]
    f=lambda z:wave([x-y for x,y in zip(z,p)])
    assert f(G)<=-g
    alt=[]
    for j in range(d):
        B=G.copy();B[j]=p[j]+(h if j else -h/R**3)
        assert grid(G)==grid(B)and f(B)>=g
        assert min(B)>0 and max(B)<1 and min(G)>0 and max(G)<1
        assert all(a==b for i,(a,b)in enumerate(zip(B,G))if i!=j)
        alt.append(B)
    return dict(d=d,m=m,p=p,forbidden=V,gamma=g,anchor=G,alternate=alt,lower=d*(m+1))
def run():
    A=[]
    for d in [2,3,4,6]:
        for m in [6,13]:
            R=12*d
            p=[F(1,2)+(1 if i==0 else -1)*F(1,4*(2**m)*(2*R**3)**i)for i in range(d)]
            A.extend([proof([F(1,2)]*d,m),proof(p,m)])
            assert A[-1]['forbidden']==[[i]for i in range(d)]+[[]]
    Path('Bands47.json').write_text(json.dumps(A,default=str,separators=(',',':'))+'\n')
    print('ray cases',len(A),'individual alternatives',sum(x['d']for x in A))
if __name__=='__main__':run()
