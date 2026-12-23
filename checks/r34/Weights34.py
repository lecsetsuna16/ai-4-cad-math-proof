"""Normalized outer weights in a rational quadratic section. Exact endpoint flags."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
if not __debug__:raise RuntimeError("need assertions")
O=F(1);H=O/2;c=O/2**30
def both(i,j):
    x,a,y,b=i;p,d,q,e=j
    l=max(x,p);r=min(y,q)
    m=(x<l or a) and (p<l or d)
    n=(y>r or b) and (q>r or e)
    if l<r or l==r and m and n:return l,m,r,n
def union(parts):
    out=[]
    for x,a,y,b in sorted(parts,key=lambda v:(v[0],not v[1])):
        if out and (out[-1][2]>x or out[-1][2]==x and (a or out[-1][3])):
            u,A,v,B=out.pop()
            out.append((u,A,max(y,v),b if y>v else B if y<v else b or B))
        else:out.append((x,a,y,b))
    return out
def exact(z,D):
    assert z>=1
    # z-.5 <= 10/(2+t) <= z+.5 for even z, strict for odd z
    even=z%2==0
    T=both((H,True,O,True),(10/(z+H)-2,even,10/(z-H)-2,even))
    if not T:return []
    if D!=None:T=both(T,(1-c,True,O,True) if D else (H,True,1-c,False))
    if not T:return []
    l,a,r,b=T
    def f(t):return (1-t)/(2+t)
    return union([(-f(l),a,-f(r),b),(f(r),b,f(l),a)])
def section(a,b):
    W=a+1+b
    return ((1+2*b)/W-1,10/W)
def main():
    out={}
    for k,D in product((3,4),(None,True,False)):
        V=exact(k,D)
        out[str((k,D))]=V
        for j in range(513):
            t=H+F(j,1024)
            for a,b in ((1,t),(t,1)):
                x,z=section(a,b)
                assert any((l<x or l==x and m) and (x<r or x==r and n) for l,m,r,n in V)==(
                    round(z)==k and (D==None or D==(abs(a-b)<=c)))
    assert exact(4,None)==[(-O/5,True,-O/20,True),(O/20,True,O/5,True)]
    assert exact(3,None)==[(-O/20,False,O/20,False)]
    assert exact(4,True)==[] and len(exact(3,False))==2
    assert section(3*O/4,3*O/4)==(0,4)
    assert union([(0,False,1,False),(1,False,2,False)])==[(0,False,1,False),(1,False,2,False)]
    print(out)
    Path('Weights34.json').write_text(json.dumps(out,indent=1,default=str))
if __name__=='__main__':main()
