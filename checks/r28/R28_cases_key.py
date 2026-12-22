"""Generates and checks two synthetic rational patches. Open AFTER freezing results.
Standard library only. --write is for first generation; default verifies the public file.
"""
import json, hashlib, sys
from fractions import Fraction as F
from pathlib import Path
from itertools import product
if not __debug__: raise RuntimeError("enable assertions")
out=Path(__file__).with_name('R28_public.json')
def add(*args):
    res={}
    for a in args:
        for k,n in a.items():res[k]=res.get(k,0)+n
    return {k:n for k,n in res.items() if n}
def mul(a,b):
    return add(*[{(i+k,j+l):x*y} for (i,j),x in a.items() for (k,l),y in b.items()])
def scale(a,x):return {k:v*x for k,v in a.items() if x*v}
def serial(a):return [[i,j,str(n)] for (i,j),n in sorted(a.items())]
def read(a):return {(i,j):F(n) for i,j,n in a}
def val(a,u,v):return sum(n*u**i*v**j for (i,j),n in read(a).items())
u={(1,0):1};v={(0,1):1};one={(0,0):1}
D=add(scale(one,3),u)
H=add(mul(v,D),scale(u,-4))
Y=mul(u,add(one,scale(u,-1)))
V=mul(v,add(one,scale(v,-1)))
# The four rows form a Hadamard matrix. The transform is inverted below.
M=((1,1,1,1),(1,-1,1,-1),(1,1,-1,-1),(1,-1,-1,1))
def case(delta):
    b=[mul(u,D),scale(mul(Y,D),-2),H,add(mul(u,H),scale(mul(mul(Y,V),D),delta))]
    cols=[add(*[scale(p,M[r][j]) for r,p in enumerate(b)]) for j in range(4)]
    assert all(add(*[scale(cols[j],F(M[r][j],4)) for j in range(4)])==b[r] for r in range(4))
    return list(map(serial,cols))
delta={'C1':F(1,8),'C2':F(0)}
obj={'equation':'f = (base + sum_i theta_i * columns[i]) / denominator. One X displacement in nm. Each array contains [u power,v power,exact coefficient].',
     'denominator':serial(D),'base':serial(mul(add(scale(u,3),scale(v,2)),D)),
     'theta_box_each':['-1/400','1/400'],'domain':'0<=u,v<=1 and v>=u/4 (known)',
     'task':'E=max_domain abs(f). pass only if E<=5 nm, fail only if E>5 nm, review only if abs(E-5)<1/10000000 nm.',
     'instrument':'R27 B. Known zero at origin. Positive interior 15-bit indices each axis, one preshared bijective chart, inverse and forward max-norm Lipschitz <=10000. Round u,v separately to nearest even 34-bit fractional grid. Rounded point must be legal. X reading nearest even nm; Y=Z=0. No tunable thresholds. Also report relaxed budgets separately.',
     'columns':{k:case(d) for k,d in delta.items()}}
if '--write' in sys.argv: out.write_text(json.dumps(obj,indent=1)+'\n',encoding='utf8')
a=json.loads(out.read_text(encoding='utf8'))
assert obj==a
for key,dd in delta.items():
    for uu,vv in product([F(i,7) for i in range(8)],repeat=2):
        den=val(a['denominator'],uu,vv)
        h=vv-4*uu/(3+uu)
        b=[uu,-2*uu*(1-uu),h,uu*h+dd*uu*(1-uu)*vv*(1-vv)]
        assert val(a['base'],uu,vv)/den==3*uu+2*vv
        assert [val(col,uu,vv)/den for col in a['columns'][key]]==[sum(M[r][j]*b[r] for r in range(4)) for j in range(4)]
    for uu in [F(i,19) for i in range(1,19)]:
        vv=4*uu/(3+uu)
        assert uu/4<vv<1
        rows=[val(col,uu,vv)/(3+uu) for col in a['columns'][key]]
        residual=[sum(F(M[r][j],4)*rows[j] for j in range(4)) for r in (2,3)]
        assert residual[0]==0 and (residual[1]==0)==(dd==0)
    print(key,'checked exact coefficients, grid and candidate arc')
print('public file SHA256', hashlib.sha256(out.read_bytes()).hexdigest())
