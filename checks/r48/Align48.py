"""Discover affine contact rows on a specified two-hole patch. Positions in row-major order."""
from fractions import Fraction as F
from itertools import product,combinations
from Basis48 import span,eye,dot
from Make48 import geometry
import json

def inputs():
    # [constant, coefficients] in micrometres, no decoder/gate/address order.
    h=[[2,1,0,0] for _ in range(9)]
    h[0]=['10/3',1,1,0]; h[8]=['13/3',-1,0,1]
    k=[[2,1,0,0,0] for _ in range(9)]
    for i,l in zip((0,2,6,8),([1,1,0,0],[0,1,1,0],[0,0,1,1],[-1,0,0,1])):
        k[i]=[5-sum(l)//2]+l
    return [dict(**geometry(),affine=z) for z in (h,k)]

def generate(data):
    hb=[tuple(map(F,v)) for v in data['affine']]
    d=len(hb[0])-1;V=tuple(product((F(0),F(1)),repeat=d))
    assert data['knots']==[[0]*3+[1]*3]*2 and min(F(a[3]) for a in data['net'])>0
    tau=data['tau_um'];P=[]
    for j,t in enumerate(hb):
        heights=[t[0]+dot(t[1:],x) for x in V]
        assert min(heights)>=0
        if max(heights)>tau:
            assert j in [0,2,6,8]
            u,v=divmod(j,3)
            assert all((u//2-a)**2+(v//2-b)**2>=r*r for a,b,r in
                       [map(F,h) for h in data['holes']])
            P.append((j,t[0]-tau,t[1:]))
    A=tuple(a for _,_,a in P)
    assert len(span(A))==len(A)
    # Reversed halfspaces. Gain is the reciprocal of the smallest power of 2
    # at least twice the maximum absolute residual, never greater than 1/4.
    L=[];offset=[]
    for j,b,a in P:
        n=4
        while n<2*max(abs(b+dot(a,x)) for x in V):n*=2
        L.append(tuple(-z/n for z in a));offset.append(F(1,2)-b/n)
    for r in eye(d):
        if len(span(tuple(L+[r])))>len(L):L.append(r);offset.append(F(0))
    L=tuple(L);R=span(tuple(u+v for u,v in zip(L,eye(d))))
    inv=tuple(v[d:] for v in R)
    def f(x):return max(b+dot(a,x) for j,b,a in P)
    for x in V:
        u=[dot(r,x)+o for r,o in zip(L,offset)]
        assert min(u)>=0 and max(u)<=1 and (min(u[:len(A)])>=F(1,2))==(f(x)<=0)
    proof={}
    for x,y in combinations(V,2):
        z=tuple((a+b)/2 for a,b in zip(x,y))
        g=min(f(x),f(y),-f(z))
        if g>proof.get('gap',0):proof=dict(type='midpoint',gap=g,x=x,y=y,z=z)
    if len(A)==d:
        a=[v[d:] for v in span(tuple(u+v for u,v in zip(A,eye(d))))]
        p=tuple(dot(r,[-b for _,b,_ in P]) for r in a)
        c=min(min(x,1-x)/sum(map(abs,r)) for x,r in zip(p,a))
        if c>0:proof=dict(type='box',gap=c/3,center=p,radius=c,right_inverse=a)
    assert proof and (proof['type']=='box' or len(A)==2)
    return dict(index=[j for j,b,a in P],rows=L,offset=offset,inverse=inv,lower=proof)

if __name__=='__main__':
    print(json.dumps(list(map(generate,inputs())),default=str))
