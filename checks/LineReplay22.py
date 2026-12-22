"""Recompute the analytic family's 90 costs, including minimax decision trees.
python LineReplay22.py /path/to/checkout/checks  (no -O). No project imports.
Only price-critical thresholds on the one-parameter family of R22 section 7.
"""
from fractions import Fraction as F
from pathlib import Path
from math import isqrt
from functools import cache
import csv,sys,json,ast
if not __debug__: raise RuntimeError('assertions required')
P=Path(sys.argv[1])
L=json.loads((P/'Line-22.json').read_text(encoding='utf8'))
Y=756000
Z=F(1190*6000*5000,3969)
def values(s,i):
    if i==4:return (1-64*s,)
    v=F([256,16384,8192,12288][i],65536)
    p=2*v*(1-v)
    f=p*s/(1-(1-p)*s)
    return (F(0),Y*(1-2*v)*f,Z*(1-p)*f)
def box(x,k):
    assert 0<=x<=1
    n=2**k
    return min(n-1,(x*n)//1)
def encode(s,i,k):
    if i==4:return (box(values(s,i)[0],k),)
    return tuple((round(x),box(x-round(x)+F(1,2),k)) for x in values(s,i))
def flatten(a,i,k):
    return a if i==4 else tuple((r<<k)+d for r,d in a)
t=F(43467669504,18395193857989)
assert F(1,1000)<=t<=F(1,250)
assert [round(x) for x in values(t,0)]==[0,14,164]
assert values(t,0)[2]==F(329,2)
assert encode(t,0,1)[2]==(164,1)
print('tie s=',t,'initial nm=',[round(x) for x in values(t,0)],
      'Z=',values(t,0)[2],'canonical',encode(t,0,1)[2],
      'canonical flat',flatten(encode(t,0,1),0,1)[2],
      'old flat',int(2*(values(t,0)[2]+F(1,2))))
for k in range(8):
    assert box(1,k)==(1<<k)-1
    for n in range(-100,100):
        y=n+F(1,2)
        assert box(y-round(y)+F(1,2),k)==(0 if n%2 else (1<<k)-1)
C2=F(9,64)*(F(Y,2)**2+(F(5,8)*Z)**2)
scale=10**85
r=isqrt(int(C2*scale**2))
assert r**2<C2*scale**2<(r+1)**2
@cache
def obs(e,i,k):
    # Bound the inverse with rational numbers; both bounds give the same response.
    lower,upper=(e/(F(z,scale)+F(5,8)*e) for z in (r+1,r))
    assert F(1,1000)<lower<upper<F(1,250)
    out=encode(lower,i,k)
    assert out==encode(upper,i,k)
    return out
@cache
def levels(g,i):
    result=[]
    for k in range(int(i==4),100):
        sig=tuple(obs(e,i,k) for e in (5000-g,F(5000),5000+g))
        fee=(5+k if i==4 else (0 if i==0 else 9)+3*k)
        result.append((i,k,fee,sig))
        if len(set(sig))==3:
            return result
    raise ArithmeticError('channel not separated')
def solve(g,policy,menu):
    # Each state contains at most three scenarios. For every possible
    # first informative prefix, split and solve the remaining branches.
    # A query that is constant can be postponed without extra payment.
    actions=[a for i in range(5) for a in levels(g,i)
             if (i==0 and a[1]==0) or {'original':i==0,'new_only':i in (1,2,3) and a[1]==0,
             'mixed':i<4,'weight_only':i==4,'all':True}[menu]]
    init=(0,2) if policy=='promise' else (0,1,2)
    @cache
    def adaptive(remaining,credit):
        if len(remaining)<2:return 0
        best=float('inf')
        for i,k,fee,sig in actions:
            if fee<=credit[i]:continue
            child={}
            for x in remaining:child.setdefault(sig[x],[]).append(x)
            if len(child)==1:continue
            paid=credit[:i]+(fee,)+credit[i+1:]
            best=min(best,fee-max(0,credit[i])+max(adaptive(tuple(xs),paid) for xs in child.values()))
        return best
    opt=adaptive(init,(-1,)*5)
    # Connected fibers: endpoints in order, at most two adjacent gaps.
    # One cheapest action per gap-pattern suffices for a fixed cover.
    fees={}
    for i,k,price,sig in actions:
        gaps=frozenset(b for a,b in zip(init,init[1:]) if sig[a]!=sig[b])
        fees[gaps]=min(fees.get(gaps,float('inf')),price)
    fixed=min((u+v for a,u in fees.items() for b,v in list(fees.items())+[(frozenset(),0)]
               if len(a|b)==len(init)-1),default=float('inf'))
    assert fixed==opt
    return (str(opt) if opt<float('inf') else ''),actions,init
n=0
for key,acts in L['masks'].items():
    g=F(key)
    for fee,i,k,mask,answers in acts:
        assert [list(flatten(obs(x,i,k),i,k)) for x in (5000-g,F(5000),5000+g)]==answers
        n+=1
with (P/'LineCosts-22.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==90
for row in rows:
    g=F(row['gamma_nm'])
    result,actions,init=solve(g,row['policy'],row['interface'])
    assert row['fixed_price']==row['adaptive_price']==result, (row,result)
    if result:
        plan=ast.literal_eval(row['asks'])
        assert len(plan)==len(set(plan))
        todo=set(plan+[(0,0)])
        used=[(price,sig) for i,k,price,sig in actions if (i,k) in todo]
        assert len(used)==len(todo) and sum(p for p,a in used)==int(result)
        assert len({tuple(a[j] for p,a in used) for j in init})==len(init)
print('PASS',n,'stored endpoint triples;',len(rows),'fixed prices, adaptive minimax prices and plans;',
      sum(row['fixed_price']=='' for row in rows),'infeasible.')
