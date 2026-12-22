"""Synthetic information-design test, not a theorem about N15.
Python 3.11+; no network or third-party packages. Truth is used only by
the simulator and the offline identity-grid obstruction, never by design().
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import json,math
if not __debug__:raise RuntimeError("keep assertions")
G=F(1,10**7)
D=325
def row(k,q):
    a=(312-12*q)/D
    b=(91+34*q)/D
    return (a,-b) if k==0 else (b,a)
def signal(k,q,x,y):
    a,b=row(k,F(q))
    return q*(a*x+b*y)
def derivative(k,q,x,y):
    a,b=row(k,2*F(q))
    return a*x+b*y
# Every derivative is multi-affine in (q,x,y). These estimates cover
# the full parameter box. A row direction changes whenever q changes.
corners=list(product([3,4],repeat=2))
ds=[[derivative(k,t,x,y)for t in (0,1)for x,y in corners]for k in (0,1)]
assert all(min(d)>0 for d in ds)
assert 312*34+12*91==11700
assert 312**2+91**2==300**2+125**2==D**2
# For any u,v, AA^T has diagonals >=1-325/D^2 and |offdiag|<=11700/D^2.
inv=F(11,10)
assert (1-F(325+11700,D*D))*inv**2>1
def eps(bits):return F(1,2**(bits+1)) if bits else F(0)
def loc(q,bits):return F(round(q*2**bits),2**bits) if bits else q
@lru_cache(maxsize=None)
def windows(k,bits):
    poss=[]
    for num in (1,3,5,7):
        t=F(num,2)
        below=[F(i,100)for i in range(1,99) if max(signal(k,F(i,100)+eps(bits),x,y)for x,y in corners)<t]
        above=[F(i,100)for i in range(1,99) if min(signal(k,F(i,100)-eps(bits),x,y)for x,y in corners)>t]
        if below and above:
            l,h=max(below),min(above)
            assert 0<l<h<1
            poss.append((t,l,h))
    return poss
def design(gamma=G,bits=30):
    # Select the smallest p passing this sufficient bound, then the
    # widest boundary guard and smallest certified diameter among the ties.
    tried=[]
    for p in range(7,21):
        N=2**p
        for div in (4,8,16,32):
            m=N//div;C=N-2*m;S=C*C
            cand=[]
            for wx,wz in product(windows(0,bits),windows(1,bits)):
                W=(wx,wz)
                # The middle image, including the two extreme search points,
                # must lie inside the retained domain V >= U/4.
                if wz[1]-eps(bits)<(wx[2]+(wx[2]-wx[1])/C+eps(bits))/4:continue
                ok=True
                for t,l,h in W:
                    a=(h-l)*N/C
                    if min(a,l*N/m,(1-h-(h-l)/C)*N/m)<=a/C:ok=False
                    if a/C>F(1,100):ok=False
                    if bits and (h-l)/S<=2*eps(bits):ok=False
                if not ok:continue
                # Twice the root-based estimator radius, squared.
                v=[max(ds[k])*((h-l)/S+2*eps(bits))/(l-eps(bits)) for k,(t,l,h)in enumerate(W)]
                bound=inv**2*sum(a*a for a in v)
                cand.append((bound,W))
            if not cand:continue
            bound,W=min(cand)
            tried.append([p,div,float(bound)**.5])
            if bound < (F(49,50)*gamma)**2:
                return {'p':p,'N':N,'guard':m,'C':C,'S':S,'bits':bits,
                        'W':W,'bound2':bound,'diameter':float(bound)**.5,
                        'paid_upper':2*(S-1).bit_length(),'tried':tried}
    raise ArithmeticError('no plan from this template')
def chart(P,i,j):
    C,N,m=P['C'],P['N'],P['guard']
    def one(i,j,w):
        _,a,b=w
        t=min(C,max(0,j-m))
        l=a+(b-a)*F(t,C*C);h=l+b-a
        if i<m:return l*F(i,m)
        if i>N-m:return 1-(1-h)*F(N-i,m)
        return l+(b-a)*F(i-m,C)
    return tuple(loc(one(x,y,w),P['bits'])for x,y,w in [(i,j,P['W'][0]),(j,i,P['W'][1])])
def index(P,k,s):
    assert 0<=s<=P['S']
    r,t=divmod(s,P['C'])
    i,j=P['guard']+r,P['guard']+t
    q=(i,j)if k==0 else(j,i)
    U,V=chart(P,*q)
    assert 0<U<1 and 0<V<1 and V>=U/4
    _,a,b=P['W'][k]
    assert (U,V)[k]==loc(a+(b-a)*F(s,P['S']),P['bits'])
    return q
def search(P,oracle):
    memo={}; intervals=[]
    for k,(threshold,l,h) in enumerate(P['W']):
        left,right=0,P['S']
        while right-left>1:
            i=(left+right)//2
            addr=index(P,k,i)
            if addr not in memo:memo[addr]=oracle(*chart(P,*addr))
            if memo[addr][2*k]<threshold:left=i
            else:right=i
        intervals.append((left,right))
    assert len(memo)<=P['paid_upper']
    pack={}
    for k,lr in enumerate(intervals):
        for s in lr:
            if s not in (0,P['S']):
                q=index(P,k,s)
                pack[q]=memo[q]
    return len(memo),pack
def receive(P,packet):
    # Rebuild both brackets from the retained raw rows only. Sentinel
    # comparisons at s=0,S are known from the public box; no tree metadata.
    y=[]
    for k,(t,l,h) in enumerate(P['W']):
        low=loc(l,P['bits']);high=loc(h,P['bits'])
        for q,r in packet.items():
            assert 0<q[0]<P['N'] and 0<q[1]<P['N']
            a,b=chart(P,*q);assert b>=a/4
            z=(a,b)[k]
            if r[2*k]<t:low=max(low,z)
            else:high=min(high,z)
        assert 0<high-low<=(h-l)/P['S']+2*eps(P['bits'])
        z=(high+low)/2
        y.append((*row(k,z),t/z))
    (a,b,e),(c,d,f)=y
    determinant=a*d-b*c
    assert determinant>0
    x=(d*e-b*f)/determinant;z=(a*f-c*e)/determinant
    E2=x*x+z*z
    radius=F(49,100)*G
    if E2<=(5-radius)**2:return 'pass'
    if E2>(5+radius)**2:return 'fail'
    return 'review'
def obstruction(p):
    # An offline pair chosen around the task threshold.
    # Identity queries: X depends on U only, Z on V only. Hence the
    # two one-dimensional scans imply equality at every legal UV address.
    x=F(7,2);y0=F(math.isqrt(int((25-x*x)*10**24)),10**12)
    a=y0-2*G;b=y0+2*G
    assert 3<a<b<4 and x*x+a*a<(5-G)**2 and x*x+b*b>(5+G)**2
    N=1<<p
    for k in (0,1):
        for i in range(N+1):
            z=F(i,N)
            assert round(signal(k,z,x,a))==round(signal(k,z,x,b)),(p,k,i)
    return [(x,a),(x,b)]
def main():
    P=design();print('derivatives',[(float(min(d)),float(max(d)))for d in ds])
    print('plan',P['p'],P['guard'],P['C'],P['S'],P['paid_upper'],P['W'],P['diameter'])
    O=obstruction(P['p']);print('identity collision',O)
    tests=O+list(product([F(3),F(4)],repeat=2))
    for i in range(33):
        x=3+F(i,32)
        for delta in [-2*G,-G,F(0),G,2*G]:
            t=(5+delta)**2-x*x
            y=F(math.isqrt(int(t*10**24)),10**12)
            if 3<=y<=4:tests.append((x,y))
    seen=[];bags=[]
    for x,y in tests:
        def oracle(u,v):return [round(signal(0,u,x,y)),0,round(signal(1,v,x,y))]
        n,packet=search(P,oracle);label=receive(P,packet)
        E=x*x+y*y
        assert ((label=='pass'and E<=25)or(label=='fail'and E>25)or(label=='review'and (5-G)**2<E<(5+G)**2))
        assert len(packet)<=4
        seen.append((n,len(packet),label))
        bags.append(dict(x=str(x),y=str(y),n=n,label=label,packet=[[i,j,z]for (i,j),z in packet.items()]))
    print('PASS',len(seen),'min/max queries',min(z[0]for z in seen),max(z[0]for z in seen),
          'max certificate',max(z[1]for z in seen),'decisions',{l:sum(z[2]==l for z in seen)for l in ['pass','fail','review']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(plan=P,cases=bags),default=str,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':main()
