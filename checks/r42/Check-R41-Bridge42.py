"""Independent rational checks for R41 and a two-dimensional test for R42.
No external packages or input. Run with python -B Check-R41-Bridge42.py.
"""
from fractions import Fraction as Q
from itertools import product
if not __debug__:raise RuntimeError('enable assertions')

# Section 5.2: the order statistics under a single parameter translation.
def signal(w,x,y):
    g=max(0,1-16*x*x)**3*max(0,1-64*y*y)**3
    return 2+5*w*g/(1+(w-1)*g)
def code(w,x,y,e):
    return round(5*(signal(w,x,y)+e))
wg,wb=Q(37,27),Q(259,81)
err=Q(1,10)
eta=Q(1,128)
a=Q(1,16)
y=Q(3,32)
assert y-eta>a+eta
assert signal(wg,0,a)==Q(9,2) and signal(wb,0,a)==Q(11,2)
good=[];bad=[]
# Because signal decreases with |x| and |y| on this range, closed endpoints
# bound both sorted coordinates even if local errors swap their order.
for lo,hi in [(0,eta/2),(eta/2,eta)]:
    good.append((code(wg,0,y+lo,err),code(wg,0,y-hi,err)))
    bad.append((code(wb,eta,y+hi,-err),code(wb,eta,y-lo,-err)))
assert good==[(13,14),(12,15)] and bad==[(14,15),(12,17)]
assert all(any(x<z for x,z in zip(g,b))for g,b in product(good,bad))
ratio=wb/wg*((1-64*(a+3*eta)**2)/(1-64*(a+eta)**2))**3
assert ratio==Q(6561,6125) and 5*(ratio-1)/4 <2*err
print('R41 sorted-code bounds',good,bad,'independent shift ratio',ratio)
# Section 6: 9 measurements on the full periodic line.
for b in [7,8]:
    N=2**b
    X=[i*N//9 for i in range(9)]
    gap=max(n-m for m,n in zip(X,X[1:]+[N]))*Q(4,N)
    loss=Q(128,5)*gap**2/8
    low=Q(11,2)-loss-err
    assert low>Q(9,2)+err
    print('R41',b,'index',X,'loss',loss,'bad reading >=',low,'code >=',round(5*low))
    assert round(5*low)==(23 if b==7 else 24)

# R42 pilot. Tensor biquadratic numerator on an axis-aligned double-hole domain.
# Unknown d=P/D. P in Q_{2,2} (bidegree at most 2, separately). Fixed D.
def D(x,y):return 1+x*y/4
def valid(x,y):
    return 0<=x<=1 and 0<=y<=1 and all((x-h)**2+(y-h)**2>=Q(1,16)**2 for h in (Q(1,4),Q(3,4)))
nodes=list(product([Q(0),Q(1,2),Q(1)],repeat=2))
assert all(valid(*p)for p in nodes)
def row(x,y):return [x**i*y**j/D(x,y)for i,j in product(range(3),repeat=2)]
def rank(a):
    pivots={}
    for v in a:
        for j,z in pivots.items():
            m=v[j];v=[x-m*y for x,y in zip(v,z)]
        if any(v):
            j=next(i for i,x in enumerate(v)if x)
            pivots[j]=[x/v[j] for x in v]
    return len(pivots)
assert rank([row(*p)for p in nodes])==9
def lag(x):return ((2*x-1)*(x-1),4*x*(1-x),x*(2*x-1))
def L(i,x,y):
    a,b=nodes[i]
    return lag(x)[i//3]*lag(y)[i%3]*D(a,b)/D(x,y)
for j,p in enumerate(nodes):
    assert [L(i,*p)for i in range(9)]==[int(i==j)for i in range(9)]
weights=[1+Q(i*j,16)for i,j in product(range(3),repeat=2)]
assert min(weights)==1 and max(weights)==Q(5,4)
# Check an independent set of off-grid evaluations and all nine omissions.
for i,j in product(range(17),repeat=2):
    x,y=Q(i,16),Q(j,16)
    if not valid(x,y):continue
    assert sum(abs(L(k,x,y))for k in range(9))<=Q(125,64)
    assert all(sum(L(k,x,y)*row(*nodes[k])[t]for k in range(9))==v for t,v in enumerate(row(x,y)))
for m in range(9):
    assert rank([row(*p)for j,p in enumerate(nodes)if j!=m])==8
assert Q(125,64)*Q(1,5)==Q(25,64)<Q(1,2)
print('R42 rank 9; all one-point omissions rank 8; interpolation radius <=',Q(25,64),'um')
print('PASS arithmetic checks. The general lower bound needs the kernel argument in the note.')
