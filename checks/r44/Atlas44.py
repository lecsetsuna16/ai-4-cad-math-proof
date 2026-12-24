"""Generate a continuous two-hole, three-source-variable proof from a fixed message.
No truth, future answer or special-subset labels as inputs. Integer vertex tests."""
import json,math,time
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
from functools import lru_cache
data=json.loads(Path('Problem44.json').read_bytes())
D=2**32
holes=[tuple(map(F,r))for r in data['holes']]
def primitive(x):
    p=math.lcm(*(F(y).denominator for y in x));z=[int(p*y)for y in x];g=math.gcd(*z) or 1
    return tuple(j//g for j in z)
def base():
    r=[]
    for j,(l,h) in enumerate(data['weightCodes']):
        l,h=F(l)-1,F(h)-1
        r.extend([((-int(j==0),-int(j==1),0,-l),False),((int(j==0),int(j==1),0,h),True)])
    l,h=map(F,data['Z00um'])
    r.extend([((0,0,-1,h-5),True),((0,0,1,5-l),False)])
    for O in data['old']:
        u,v=map(F,O['uv']);k=O['code'];e=F(O['epsilon']);h=F(O['step'])
        for f in (-1,1):
            t=k*h+f*(h/2+e)-5
            r.append(((f*(2-t)*u,f*(2-t)*v,-f,f*(u*u+v*v+t)),bool(k%2)))
    return [(primitive(h),t)for h,t in r]
def legal(x,y):
    return 0<=x<=1 and 0<=y<=1 and all((x-a)**2+(y-b)**2>=r*r for a,b,r in holes)
def menu():
    l,h=map(F,data['summary']['roi']);n=data['summary']['grid']
    return [(x,y)for x,y in product([F(i,n)for i in range(n+1)if l<=F(i,n)<=h],repeat=2) if (x or y) and legal(x,y)]
def row(q):
    x,y=q;return primitive((2*x,2*y,-1,x*x+y*y))
def det(a,b,c):
    return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
def cross(rows):
    a,b,c,d=zip(*rows);n=det(a,b,c)
    if n:
        v=(det(d,b,c),det(a,d,c),det(a,b,d),n)
        g=math.gcd(*v)*(1 if n>0 else -1)
        return tuple(k//g for k in v)
def slack(z,h):return h[3]*z[3]-h[0]*z[0]-h[1]*z[1]-h[2]*z[2]
def vertices(hist,rows):
    return sorted({z for sub in combinations([a for a,t in hist]+rows,3)
       if (z:=cross(sub))and all(slack(z,a)>=0 for a,t in hist)})
def rad(z,m,n,trim=True):
    # Compare max registered displacement with 5+m/n using integer cross multiplication.
    # s=(1-m/(2n))*x is inside the outer frame. If s in hole use its nearest rim.
    A,B,C,L=z;U=(2*n-m)*A;V=(2*n-m)*B;Q=2*n*L
    h=U*U+V*V-2*Q*(C*n+L*m)
    if trim:
        for i,j,r in iholes:
            k=(U*unit-i*Q)**2+(V*unit-j*Q)**2
            T=r*Q
            if k<T*T:
                # sign(h*unit^2 - k - T^2 + 2*T*sqrt(k))
                a=h*unit**2-k-T*T
                if a>0:return 1
                return 4*T*T*k-a*a
    return h
unit=math.lcm(*(t.denominator for q in holes for t in q))
iholes=[tuple(int(x*unit)for x in q)for q in holes]
def scale(z,trim=True):
    lo,hi=-1,D
    if rad(z,0,D,trim)<=0:return 0
    while hi-lo>1:
        j=(lo+hi)//2
        if rad(z,j,D,trim)>0:lo=j
        else:hi=j
    return hi
def bits(mask):
    while mask:
        b=mask&-mask;yield b.bit_length()-1;mask^=b
def prune(C):
    out=[]
    for x in sorted(set(C),key=lambda x:(x.bit_count(),x)):
        if not any(not y&~x for y in out):out.append(x)
    return tuple(out)
@lru_cache(None)
def exact(C):
    if not C:return 0
    if not C[0]:return -1
    # Solve the transversal problem. Branch on the smallest unhit conflict.
    R=[]
    for i in bits(C[0]):
        q=exact(tuple(x for x in C if not x>>i&1))
        if q>=0:R.append(q|(1<<i))
    return min(R,key=lambda x:(x.bit_count(),x),default=-1)
def minsets(loss):
    levels=sorted(set([0]+list(loss.values())))
    def oracle(h):return exact(prune(m for m,z in loss.items()if z>h))
    ans=[]
    for m in range(len(Q)+1):
        l,r=-1,len(levels)-1
        while l+1<r:
            i=(l+r)//2;w=oracle(levels[i])
            if w>=0 and w.bit_count()<=m:r=i
            else:l=i
        t=levels[r];on=oracle(t);off=exact(prune(mk for mk,val in loss.items()if val>=t))
        assert on>=0 and on.bit_count()<=m and (off<0 or off.bit_count()>m)
        ans.append([m,t,list(bits(on)),None if off<0 else off.bit_count()])
    return ans
def weights(z):
    a,b,c,d=z;return [str(F(k,d))for k in (a,b,c)]
H=base();Q=menu();R=list(map(row,Q));anchor=(1,1,0,4)
def solve():
    t0=time.perf_counter()
    V=vertices(H,R);records=[];loss={};mother={};raw={}
    for z in V:
        m=sum(1<<i for i,h in enumerate(R)if slack(z,h)<0)
        p=scale(z);s=scale(z,False)
        a,b,c,d=z;u=max(0,F(a*a+b*b-c*d,d*d))
        records.append([z,m,p,s,str(u)])
        for l,val in [(loss,p),(mother,s),(raw,u)]:l[m]=max(val,l.get(m,0))
    opt=minsets(loss);boxed=minsets(mother)
    def evaluate(sel,j=2):
        risk=max((z for z in records if not z[1]&sel),key=lambda z:F(z[j]))
        return [risk[j],risk[0]]
    # Closing the base before taking extrema is justified by the common Slater source.
    x=(5,5,4,20)
    assert all(slack(x,h)>0 for h,b in H)and all(slack(x,r)>0 for r in R)
    print('menu',Q,'vertices',len(V),'distinct masks',len(loss),'exact states',exact.cache_info(),flush=True)
    for m,t,g,lb in opt:
        if m==0 or t!=opt[m-1][1]:print('budget',m,'up',t/D,'ids',g,'mother',boxed[m][1]/D,'minimum cheaper test',lb)
    # Counterexample driven refinement. Do not buy any response.
    target=[]
    for T in map(F,data['summary']['tolerance']):
        cuts=[];chain=[]
        while True:
            sel=exact(prune(cuts))
            if sel<0:break
            val,v=evaluate(sel)
            if rad(v,T.numerator,T.denominator)<=0:
                allrisk=[(z,m)for z,m,*_ in records if not sel&m and rad(z,T.numerator,T.denominator)>0]
                if not allrisk:break
                v=allrisk[0][0]
            m=sum(1<<i for i,h in enumerate(R)if slack(v,h)<0)
            assert not sel&m
            cuts.append(m);chain.append([list(bits(sel)),v,m])
        print('tol',T,'constraints',len(cuts),'selected',sel if sel<0 else list(bits(sel)))
        target.append(dict(t=str(T),history=chain,selected=sel))
    # Store one witness per mask and the worst path for each budget.
    tra=[];s=0
    while True:
        val,v=evaluate(s);tra.append([list(bits(s)),val])
        if s.bit_count()==len(R):break
        j=min((i for i in range(len(R))if not s>>i&1),key=lambda i:F(slack(v,R[i]),R[i][3]))
        if slack(v,R[j])>=0:break
        s|=1<<j
    # Unweighted comparison uses max(a^2+b^2-c) ignoring the holes and the denominator.
    vert=minsets(raw)
    for row_ in vert:
        row_[1]=str(row_[1]);row_.append(evaluate(sum(1<<i for i in row_[2]))[0])
    out=dict(den=D,base=H,menu=[[str(x),str(y)]for x,y in Q],directions=R,anchor=x,vertices=len(V),masks=len(loss),curve=opt,
       mother=boxed,unscaled=vert,targets=target,greedy=tra,worst=[evaluate(sum(1<<i for i in g))for m,t,g,l in opt])
    Path('Atlas44.json').write_text(json.dumps(out,indent=1),encoding='utf8')
    print('time',round(time.perf_counter()-t0,3))
if __name__=='__main__':solve()
