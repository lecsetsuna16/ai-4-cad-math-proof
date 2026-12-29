"""Second calculation, interpolating the projected normal, not multiplying control polygons."""
from fractions import Fraction as Q
from math import comb
from itertools import product
def interpolate(f,n):
    R=[[Q(comb(n,i)*j**i*(n-j)**(n-i),n**n) for i in range(n+1)]+[f(Q(j,n))] for j in range(n+1)]
    for i in range(n+1):
        v=R[i][i];R[i]=[x/v for x in R[i]]
        for j in range(n+1):
            if i!=j:R[j]=[x-R[j][i]*y for x,y in zip(R[j],R[i])]
    return [r[-1] for r in R]
def S(u,v):
    t=Q(11,10)*(2*u-1);r=1+v
    return r*(1-6*t*t+t**4),4*r*t*(1-t*t),t**3*(v-Q(1,2))/16
def cross(x,y):return tuple(x[i]*y[j]-x[j]*y[i] for i,j in [(1,2),(2,0),(0,1)])
def normal(u,v):
    t=Q(11,10)*(2*u-1);r=1+v
    a=[Q(11,5)*h for h in [r*(4*t**3-12*t),r*(4-12*t*t),3*t*t*(v-Q(1,2))/16]]
    b=[1-6*t*t+t**4,4*t*(1-t*t),t**3/16]
    return cross(a,b)
def run():
    H=[[interpolate(lambda u:S(u,j)[i],4) for i in range(3)] for j in range(2)]
    P=[(*[H[j][i][k] for i in range(3)],1) for k,j in product(range(5),range(2))]
    T=[interpolate(lambda u:-normal(u,j)[2],7) for j in [0,1]]
    assert min(map(min,T))==Q(46572009,8750000)
    c=normal(Q(1,2),Q(1,2));assert c[:2]==(0,0) and c[2]<0
    # A finite witness search via a generic rational grid (not needed in the coefficient test).
    seen={};pair=None
    for n in range(2,33):
        for i in range(1,n):
            t=Q(i,n);u=(t,Q(1,2));x=S(*u)
            if x in seen and seen[x]!=u:pair=[seen[x],u];break
            seen[x]=u
        if pair:break
    N=[normal(*u) for u in pair];assert any(cross(*N))
    t=Q(11,10);assert Q(3,2)*(t**4-t**2+1)<2 and Q(9,8)>1
    assert x==(-6,0,0)
    return dict(deg=[4,1],H=P,center=c,coeff=T,pair=pair,point=x,normals=N,projected_degree_XY=-2)
if __name__=='__main__':print(run())
