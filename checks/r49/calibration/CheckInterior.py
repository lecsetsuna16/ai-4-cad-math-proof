"""Independent extension of the synthetic R48 panel. No other files needed.
By default only verify the exact formulas. Optionally pass the R48 folder to test
the original Discover48 recognizer and match the published reference net.
"""
from fractions import Fraction as F
from itertools import product
import math,sys,json
from pathlib import Path
if not __debug__: raise RuntimeError("Assertions required")
q=F(1,2)
base=[(2*i,j,F(i*j,50),[1,F(3,4),1][i]*[1,F(5,4),1][j]) for i,j in product(range(3),repeat=2)]
holes=[(F(1,4),F(1,4),F(1,16)),(F(3,4),q,F(1,12))]
def kept(u,v,r):
    return all((u-a)**2+(v-b)**2>=c*c for a,b,c in holes+[(q,q,r)])
def bern(t):
    return ((1-t)**2,2*t*(1-t),t*t)
def response(u,v):
    coeff=[x*y*row[3] for (x,y),row in zip(product(bern(u),bern(v)),base)]
    return coeff[4]/sum(coeff)
def A(s):return (1-4*s)/(1+4*s/7)
def B(t):return (1-4*t)/(1-4*t/9)
def envelope(r):return F(5,21)*B(r*r)
def distance2(p,x,y,z):return (x*x+y*y)*p*p+(3+(z-3)*p)**2
def surface(u,v,net):
    w=[x*y*row[3] for (x,y),row in zip(product(bern(u),bern(v)),net)]
    return [sum(h*row[j] for row,h in zip(net,w))/sum(w)for j in range(3)]
def net_with_center(x,y,z):
    return [tuple(row[j]+F(delta[j],1000) for j in range(3))+(row[3],)
            for i,row in enumerate(base) for delta in [(x,y,z) if i==4 else (0,0,3)]]
R=F(3,20)
# On s+t=r^2, the log derivative of A(s) is at most -4.
# The magnitude of the log derivative of B(t) is strictly smaller than 4.
assert F(32,9)/((1-4*R*R)*(1-4*R*R/9))<4
assert all((a-q)**2+(b-q)**2>(c+R)**2 for a,b,c in holes)
assert distance2(envelope(F(3,22)),0,0,12)==25
assert 3+F(5,21)*(F(57,5)-3)==5
trials=[(0,0,11,F(0),True),(0,0,12,F(0),False),(3,4,11,F(0),False),
        (0,0,12,F(1,8),False),(0,0,12,F(3,22),True),(0,0,12,R,True)]
for x,y,z,r,ok in trials:
    u,v=q,q+r
    net=net_with_center(x,y,z)
    assert kept(u,v,r) and response(u,v)==envelope(r)
    aa,bb=surface(u,v,net),surface(u,v,base)
    d2=sum((1000*(i-j))**2 for i,j in zip(aa,bb))
    assert d2==distance2(envelope(r),x,y,z) and (d2<=25)==ok
    print((x,y,z),str(r),str(d2),round(math.sqrt(d2),9),ok)
# Grid is only a supplemental identity check. The maximum is bounded analytically above.
for u,v in product([F(i,40) for i in range(41)],repeat=2):
    p=response(u,v)
    assert p==F(5,21)*A((u-q)**2)*B((v-q)**2)
    if u in (0,1) or v in (0,1):assert p==0
    for _,_,_,r,_ in trials:
        if kept(u,v,r):assert p<=envelope(r)
print('Exact formula, boundary, peak points and 1681 grid cross-checks passed.')
if len(sys.argv)>1:
    d=Path(sys.argv[1]).resolve()
    prior=json.loads((d/'evidence/Controls48.json').read_bytes())[0]
    assert [tuple(map(F,row))for row in prior['net']]==base
    assert [tuple(map(F,row))for row in prior['holes']]==holes
    assert prior['knots']==[[0,0,0,1,1,1]]*2
    sys.path.insert(0,str(d))
    import Discover48
    # H11 = 11+x^2 for x in [0,1]. Others fixed at 3.
    prior.update(dimension=1,dz_um=[[[[0],'11'],[[2],'1']] if i==4 else [[[0],'3']] for i in range(9)])
    try:
        Discover48.discover(prior)
    except AssertionError as exc:
        import traceback
        frame=traceback.extract_tb(exc.__traceback__)[-1]
        print('Original solver guard:',frame.name,frame.lineno,frame.line)
        assert 'kept' in frame.line
    else:
        raise AssertionError('Original solver behavior changed; review again.')
