"""R51 regression with a second clearance proof by strong log convexity."""
import sys,json
from pathlib import Path
from fractions import Fraction as F
from copy import deepcopy
from collections import Counter
P=Path(__file__).resolve().parent/'input'
def H(x,y):return 1+(2*x*x+y*y)/20
def G(x,y):return (16*x*(1-x)*y*(1-y))**3
def grad(x,y):
    return [z/(k*H(x,y))+3*(2*z-1)/(z*(1-z)) for z,k in ((x,5),(y,10))]
def minimum(digits=32):
    x=y=F(1,2);a=10**digits
    for _ in range(18):
        l,r=grad(x,y)
        x,y=[F(round(a*(b-c/24)),a) for b,c in [(x,l),(y,r)]]
    R=H(x,y)/G(x,y);loss=sum(t*t for t in grad(x,y))/48
    return (x,y),R*(1-loss),R
def old():
    sys.path.insert(0,str(P))
    from Check51 import run,evalrow
    data=json.loads((P/'Network51.json').read_bytes())
    bottom=json.loads((P/'Defects51.json').read_bytes())['intersection']['floor']
    assert [i for i,q in enumerate(bottom['H']) if F(q[2])]==[126]
    assert all(F(q[3])==1 for q in bottom['H'])
    assert F(bottom['H'][126][2])==F(256,25)*F('1.0375')
    r,lo,hi=minimum()
    assert F('1.03725071449')<lo<=hi<F('1.03725071450') and hi-lo<F(1,10**45)
    cases=[]
    for a in (F('1.0372'),F('1.0374'),F('1.0375')):
        g=deepcopy(data);b=g['faces']['floor']=deepcopy(bottom)
        b['H'][126][2]=str(a*F(256,25));base=run(g)
        assert base['glued'] and Counter(e['result']['grade'] for e in base['edges'].values())==dict(G2=9,G0=28)
        assert base['global_check']['solid'] is (False if a==F('1.0375') else None)
        def gap(x,y):
            top=evalrow(g['faces']['NE'],x/(2-x),y)
            bot=evalrow(b,(1+x)/2,(1+y)/2)
            assert top==(x,y,H(x,y)) and bot==(x,y,a*G(x,y))
            return top[-1]-bot[-1]
        c=min(gap(F(i,8),F(j,8)) for i in range(1,8) for j in range(1,8))
        assert c==F('1.0375')-a
        result=dict(A=a,min49_um=1000*c,old=base['global_check']['method'],off_um=1000*gap(F('.496'),F('.498')))
        if a<lo:
            result.update(status='separate',vertical_floor_um=1000*(1-a/lo))
        else:
            assert a>hi and gap(*r)<0<gap(F(0),F(0))
            result.update(status='cross',negative_um=1000*gap(*r),positive=[0,0])
        print(a,result['status'],float(result['min49_um']),float(result['off_um']),float(result.get('vertical_floor_um',0)))
        cases.append(result)
    def rays(a,b,e):
        if (1-e)**2*(1+a*a)*(1+b*b)<=(1+a*b)**2:return 1
        c=(a+b)/2
        return rays(a,c,e)+rays(c,b,e)
    count=[4*rays(F(0),F(1),e) for e in [F('0.005'),F('0.0045')]]
    assert count==[48,52]
    pi=F(314159265358979323846,10**20)
    def coslimits(n):
        from math import factorial
        def approx(x,k):return sum((-1)**j*(x/n)**(2*j)/factorial(2*j) for j in range(k+1))
        return approx(pi+F(1,10**20),7),approx(pi,6)
    free=[next(n for n in range(10,100) if coslimits(n)[0]>=1-e>coslimits(n-1)[1]) for e in (F('0.005'),F('0.0045'))]
    assert free==[32,34] and F('8.25734057')**2<F(3341,49)<F('8.25734059')**2
    return dict(xy=r,critical=[lo,hi],cases=cases,rational=count,equal_angles=free)
if __name__=='__main__':
    import decimal as d
    u=old()
    for z in u['critical']:print(d.Decimal(z.numerator)/d.Decimal(z.denominator))
    print(tuple(map(float,u['xy'])))
