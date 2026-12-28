"""Independent interval audit of the two tight edge regions and the four isolating boxes."""
from fractions import Fraction as Q
from itertools import product
from math import isqrt
import json
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
class I:
    def __init__(self,a,b=None):
        self.l=Q(a);self.h=self.l if b is None else Q(b)
        assert self.l<=self.h
    def __add__(a,b):
        b=wrap(b);return I(a.l+b.l,a.h+b.h)
    __radd__=__add__
    def __neg__(a):return I(-a.h,-a.l)
    def __sub__(a,b):return a+(-b)
    def __rsub__(a,b):return -a+b
    def __mul__(a,b):
        b=wrap(b);v=[x*y for x,y in product((a.l,a.h),(b.l,b.h))]
        return I(min(v),max(v))
    __rmul__=__mul__
    def __truediv__(a,b):
        b=wrap(b);assert b.l>0;return a*I(1/b.h,1/b.l)
    def __rtruediv__(a,b):return wrap(b)/a
    def __pow__(a,n):
        if n==0:return I(1)
        if n>1 and n%2==0 and a.l<=0<=a.h:return I(0,max(-a.l,a.h)**n)
        return I(min(a.l**n,a.h**n),max(a.l**n,a.h**n))
    def sqrt(a):
        d=2**195
        return I(Q(isqrt(a.l*d*d//1),d),Q(1+isqrt(a.h*d*d//1),d))
    def inside(a,x,y):return Q(x)<a.l and a.h<Q(y)
def wrap(x):return x if isinstance(x,I)else I(x)
T=Q(501,100);O=Q(1,2)
def table(k):
    n,S=json.loads(Path('Spec45.json').read_bytes())['tables'][k]
    return [(Q(x,n),Q(y,n))for x,y in S]
def mass(u,v):
    def b(t):return [(1-t)**2,2*t*(1-t),t*t]
    return [x*y for x in b(u)for y in b(v)][1:-1]
def L(u,v):
    return sum((1+Q((i+1)%3,4))*t*(1 if i<2 else -1)for i,t in enumerate(mass(u,v)))
def cap(s,h,k,d=5):
    u,v=s;D=1+v/2;x=L(u,v)
    a=d*D
    return 2*v*O-u*u-v*v+x*h+(5-d)*D+k*(x*h)**2/(a+wrap(a*a-k*(x*h)**2).sqrt())
def axis(v,h,k): # complete second derivative with signed radial term
    m=Q(5,2);x=m*v-v*v;xp=m-2*v
    a=T*(1+v/2);R=(a*a-k*(h*x)**2).sqrt()
    val=v-v**2+(5-T)*(1+v/2)+h*x+k*(h*x)**2/(a+R)
    deriv=1-2*v+Q(5,2)+h*xp-(T*a/2-k*h*h*x*xp)/R
    second=-2-2*h+k*h*h*(a*xp-T*x/2)**2/R**3-2*k*h*h*x/R
    rho=x+k*h*x*x/R
    return val,deriv,second,rho
def segment(x,y,n):
    for j in range(n):yield I(x+(y-x)*j/n,x+(y-x)*(j+1)/n)
def analytic(key,k):
    S=table(key)
    assert S[2]==S[1][::-1] and set(S)=={(v,u)for u,v in S}
    s=S[1];us,vs=s;ds=1+vs/2;Ls=L(*s)
    a=Q(31,64);b=Q(33,64);h=I('0.004','0.006')
    r=I(0,'0.002');lm=I('0.60','0.81');root2=I(2).sqrt()
    V=I(a,b);U=I(0,Q(1,64))
    assert abs(5-T)==Q(1,100) and 2*h.h**2<25*r.h**2 and T*T-2*h.h**2>25
    # Uniform sign of the two affine parameter slopes of the relaxed necessary inequality.
    gq=(1+r*r).sqrt();gs=(1+(lm*r)**2).sqrt()
    h1=h*(I(-2,2)+root2*r*I(-2,2))
    for j,(q,w)in enumerate(((U,us),(V,vs))):
        slope=(7-T*gq)*q+(-7+5*gs)*w+h1
        if j==0:assert slope.h<0
        else:assert slope.l>0
    assert T*(1+a/2)>5*ds*lm.h
    # Uniform analytic upper for each v and both axes.
    for u,v in product(segment(0,Q(1,64),4),segment(a,b,8)):
        Lq=L(u,v);D=1+v/2
        assert Lq.inside('0.85','1.08')
        Lp=-2*(1-u)*(2*D-(1-v)**2)+3*u*v**2
        assert Lp.h<0
        Rs=(25*ds**2-k*(h*Ls)**2).sqrt()
        Rq=(T*T*D**2-k*(h*Lq)**2).sqrt()
        lam=Ls*Rq/(Lq*Rs)
        assert lam.inside(lm.l,lm.h)
        for i,(x,y)in enumerate(zip(mass(u,v),mass(us,vs))):
            if i<2:assert (x-y).l>0 and (x-lam*y).l>0
            else:assert (x-y).h<0 and (x-lam*y).h<0
    assert axis(I(a),h,k)[1].l>0 and axis(I(b),h,k)[1].h<0
    _,deriv,second,speed=axis(V,h,k)
    assert second.inside('-2.1','-1.9') and deriv.inside(-1,1)
    assert (speed-Ls-k*h*Ls**2/Rs).l>Q(1,4)
    # Feasibility strictly on the limiting face except for b=1/2 itself.
    c=cap(s,h,k)
    assert c.inside('0.23','0.25')
    assert all((cap(q,h,k)-c).h<0 for q in S if q!=s)
    assert (7-(4+c)/I('1.5')).inside(4,Q(19,4))
    assert (4-c-h).inside(Q(119,32),Q(159,32)) and h.h<Q(1,32)
def verify():
    B=json.loads(Path('Limits46.json').read_bytes())
    assert [(a['name'],a['k'])for a in B]==list(product('AB',[2,0]))
    for z in B:
        name=z['name'];k=z['k'];s=table(name)[1]
        analytic(name,k)
        p,q=map(Q,z['bracket_um']);x,y=map(Q,z['vbox'])
        assert Q(4,1000)<p<q<Q(6,1000)and q-p==Q(1,10**18)
        assert Q(31,64)<x<y<Q(33,64)
        assert axis(I(x),I(p,q),k)[1].l>0>axis(I(y),I(p,q),k)[1].h
        v=I((x+y)/2);a,b,d,zp=axis(v,I(p),k)
        # concavity gives tangent upper bound on the entire isolated stationary interval.
        lo=a-cap(s,I(p),k)+b*I(x-v.l,y-v.h)
        hi=axis(v,I(q),k)[0]-cap(s,I(q),k)
        assert lo.h<0<hi.l
        print(name,k,'end tests',float(lo.h),float(hi.l),'rho in nm',p*1000,q*1000)
if __name__=='__main__':verify()
