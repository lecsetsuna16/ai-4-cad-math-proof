"""A rational null witness for an irregular 8-point history, and exact periodic sampling bounds."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from functools import lru_cache
import json
def matrix(P,z):
    n=len(P);h=F(4,n);rows=[]
    for p in P:
        a=((p-z)/h)%n;i=int(a);t=a-i
        R=[F(0)]*n
        for j,y in enumerate([(1-t)**2/2,F(1,2)+t-t*t,t*t/2]):
            R[(i+j-1)%n]+=y
        rows.append(R)
    return rows
def det(M):
    Y=[row[:] for row in M];ans=1
    for k in range(len(Y)):
        j=next((j for j in range(k,len(Y))if Y[j][k]),None)
        if j is None:return F(0)
        if j!=k:Y[j],Y[k]=Y[k],Y[j];ans=-ans
        a=Y[k][k];ans*=a
        for row in Y[k+1:]:
            f=row[k]/a
            for i in range(k,len(Y)):row[i]-=f*Y[k][i]
    return ans
def extremum(v):
    vals=[]
    for i,b in enumerate(v):
        a,c=v[i-1],v[(i+1)%len(v)];d=a-2*b+c
        t=[F(0),F(1)]
        if d and 0<(a-b)/d<1:t.append((a-b)/d)
        vals.extend((a+b)/2+(b-a)*x+d*x*x/2 for x in t)
    return min(vals),max(vals)
def run():
    # non-equally spaced dyadic transverse nodes, one test at each s.
    P=[F(q,64)for q in (1,36,64,108,135,159,187,228)]
    n=len(P);h=F(4,n);d=det(matrix(P,0));assert d and d==-det(matrix(P,h))
    a,b=F(0),h
    for it in range(48):
        z=(a+b)/2;M=matrix(P,z);q=det(M)
        # cofactors of an arbitrary row
        v=[(-1)**j*det([r[:j]+r[j+1:]for r in M[1:]])for j in range(n)]
        if any(v):
            l,u=extremum(v)
            k=max((l,u),key=abs)
            v=[t/k for t in v]
            if max(abs(sum(x*y for x,y in zip(r,v)))for r in M)<F(1,100):break
        if q*d<=0:b=z
        else:a=z
    else:raise RuntimeError
    f=[F(47,10)+F(4,5)*x for x in v]
    lb,ub=extremum(f)
    values=[sum(u*x for u,x in zip(r,f))for r in M]
    assert ub==F(11,2)and lb>=F(39,10)
    assert all(round(5*(v-F(1,10)))==23 for v in values)
    assert all(abs(f[i-1]-2*y+f[(i+1)%n])<=F(128,5)*h*h for i,y in enumerate(f))
    plan=[round(F(256*i,9))for i in range(9)]
    gap=F(max(q-p for p,q in zip(plan,plan[1:]+[256])),64)
    loss=F(128,5)*gap**2/8
    assert round(5*(F(27,5)-loss))>23
    out=dict(example=P,shift=z,control_um=f,values=values,range_um=[lb,ub],determinant0=d,
        nine_indices=plan,loss_um=loss,worst_high_code=round(5*(F(27,5)-loss)))
    print('explicit shifted spline',z,'9 probes',plan,'worst upper loss',loss)
    Path('Spline41.json').write_text(json.dumps(out,default=str,indent=1),encoding='utf8')
if __name__=='__main__':run()
