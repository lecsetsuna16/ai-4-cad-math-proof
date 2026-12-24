"""Certified projected-physical coverage at fine dyadic cells. No interior labels."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
holes=[(1,F(1,2)),(3,F(3,2))]
def norm(p,c):return (p[0]-c[0])**2+(p[1]-c[1])**2
def ell(p,c):return (4*(p[0]-c[0]))**2+(8*(p[1]-c[1]))**2
def legal(p):return 0<=p[0]<=4 and 0<=p[1]<=2 and all(ell(p,c)>=1 for c in holes)
def points(b):
    n=1<<b
    return [(F(4*i,n),F(2*j,n))for i in range(n+1)for j in range(n+1)if legal((F(4*i,n),F(2*j,n)))]
def tile(A):
    Tmax=F(7,80);cert=[];peak=0
    def visit(u,v,t,path,ids):
        nonlocal peak
        corners=list(product((u,u+2*t),(v,v+t)))
        for j,c in enumerate(holes):
            if all(ell(p,c)<1 for p in corners):
                cert.append([path,-1-j]);return
        mid=(u+t,v+t/2)
        R=sorted((norm(mid,A[i]),i)for i in ids if not (
            u-A[i][0]>F(3,10) or A[i][0]-u-2*t>F(3,10) or
            v-A[i][1]>F(3,10) or A[i][1]-v-t>F(3,10)))
        for _,i in R:
            r=max(norm(p,A[i])for p in corners)
            if r<=Tmax:
                cert.append([path,i]);peak=max(peak,r);return
        assert len(path)<12
        for a,b in product([0,1],repeat=2):visit(u+a*t,v+b*t/2,t/2,path+str(2*a+b),[i for h,i in R])
    visit(F(0),F(0),F(2),'',range(len(A)))
    return cert,peak
def run():
    A=points(3);assert len(A)==79
    witness=[]
    for p in A:
        x,y=p
        q=x+(F(3,16)if x<2 else -F(3,16)),max(F(1,512),min(F(2)-F(1,512),y))
        assert legal(q)and all(ell(q,c)>1 for c in holes)
        assert min(norm(q,r)for r in A if p!=r)>F(31,100)**2
        witness.append(q)
    B=list(product([F(1+3*i,8)for i in range(11)],[F(j,16)for j in (3,10,16,22,29)]))
    assert all(legal(p)for p in B)
    cases=[]
    for b,V in [(3,A),(5,B)]:
        c,r=tile(V)
        cases.append(dict(b=b,addresses=[[int(x*2**b/4),int(y*2**b/2)]for x,y in V],
                         leaves=c,max_sq=r,witness=witness if b==3 else None))
        print('depth',b,len(V),'meters',len(c),'leaves',sum(j<0 for _,j in c),'out',r,float(r))
    Path('Cover42.json').write_text(json.dumps(cases,default=str,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
