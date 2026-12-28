"""Algebraic local threshold isolation, with rational outward square roots."""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import itertools,json
T=F(501,100); l=F(31,64); r=F(33,64); e=F(1,64)
eps=F(1,10**55)
def root(p):
    n=isqrt(p//(eps**2));x=n*eps
    assert x*x<=p<(x+eps)**2
    return x
def table(key):
    n,S=json.loads(Path('Spec45.json').read_bytes())['tables'][key]
    return [(F(a,n),F(b,n))for a,b in S]
def data(u,v):
    d=1+v/2
    L=(1-u)**2*(2*d-(1-v)**2)-d+F(3,2)*(u*v)**2
    return d,L,v-v*v-u*u
def part(q,h,m,k):
    d,x,y=data(*q)
    return 5*d+y+h*x,m*m*d*d-k*(h*x)**2
def value(q,h,m,k):
    a,p=part(q,h,m,k)
    return a-root(p)
def grad(v,h,k): # sign via squared terms
    assert l<=v<=r
    D,L,J=data(0,v)
    xp=F(5,2)-2*v
    M=F(7,2)-2*v+h*xp
    B=T*T*D/2-k*h*h*L*xp
    P=T*T*D*D-k*(h*L)**2
    assert min(M,B,P)>0
    return M*M*P-B*B
def locate(h,k):
    a,b=l,r
    for _ in range(100):
        v=(a+b)/2
        if grad(v,h,k)>0:a=v
        else:b=v
    assert grad(a,h,k)>0>=grad(b,h,k)
    return a,b
def sign(h,s,k):
    a,b=locate(h,k);v=(a+b)/2
    z=value((0,v),h,T,k)-value(s,h,5,k)
    # two square root roundings and maximum of an 8-Lipschitz function
    if z>2*eps:return 1
    if z+8*(b-a)+2*eps<0:return -1
    raise ArithmeticError('not separated')
def isolate(s,k): # starting bracket [4,6] nm
    n=10**15
    a,b=4*n,6*n
    while b-a>1:
        u=(a+b)//2
        if sign(F(u,n*1000),s,k)>0:b=u
        else:a=u
    lo=F(a,1000*n);hi=F(b,1000*n)
    assert sign(lo,s,k)<0<sign(hi,s,k)
    u=locate(lo,k)[0];v=locate(hi,k)[1]
    # stationary position monotone by mixed derivative, verified independently by interval root signs
    m=10**15; vl=F(u*m//1-1,m); vr=F(v*m//1+2,m)
    return [lo,hi,vl,vr]
def poles(b,h,c,k):
    A=[];Z=[]
    for i,j in itertools.product(range(3),repeat=2):
        x=F(i,2);y=F(j,2);w=1+b*y
        G=[4000*x*w,2000*(y+b*int(j==2)),80*x*(y+b*int(j==2))+5*w+2*b*y-int(i==2)-int(j==2)-c]
        d=(h if i==0 else -h) if 0<i+j<4 else F(0)
        v=[d if k else F(0),d if k else F(0),d]
        A.append([*( (t+w*s)/1000 for t,s in zip(G,v)),w])
        if 0<i+j<4:Z.append(v)
    return dict(a=0,b=b,c=c,net=A,delta=Z,err=F(35,8)-7+(4+c)/(1+b))
def run():
    cases=[]
    for name,k in itertools.product('AB',[2,0]):
        s=table(name)[1]
        lo,h,x,y=isolate(s,k)
        b=F(1,2)-F(1,10**32)
        u,v=s
        d=1+b*v
        L=(1-u)**2*(2*d-(1-v)**2)-d+(1+b)*(u*v)**2
        c=5*d+2*b*v-v*v-u*u+h*L-root(25*d*d-k*h*h*L*L)
        m=(x+y)/2
        cases.append(dict(name=name,k=k,bracket_um=[lo,h],vbox=[x,y],site=[0,m],source=poles(b,h,c,k)))
        print(name,k,'nm',[(w*10**18)//1 for w in [lo,h]],'v',[(w*10**15)//1 for w in [x,y]])
    Path('Limits46.json').write_text(json.dumps(cases,default=str,indent=1)+'\n')
if __name__=='__main__':run()
