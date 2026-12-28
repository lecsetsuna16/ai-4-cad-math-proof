"""Independent certificate audit. No imports from the searcher, LP, or generation code."""
from fractions import Fraction as Q
import gzip,json,itertools,math
from pathlib import Path
from functools import cache
from CheckAtlas44 import vertex,H,at
if not __debug__:raise RuntimeError('enable assertions')
def read(name):
    f=Path(name);p=f.read_bytes()
    return json.loads(gzip.decompress(p) if name.endswith('.gz') else p)
def load(name):return read(name+'.json.gz')
def pts(S):return [tuple(map(Q,row)) for row in S]
def keep(u,v):
    return (0<=u<=1 and 0<=v<=1 and (4*u-1)**2+(4*v-1)**2>=Q(1,16)
        and (4*u-3)**2+(4*v-2)**2>=Q(1,9))
def menu(n=16,ring=False):
    return [(i/Q(n),j/Q(n))for i,j in itertools.product(range(n+1),repeat=2)if keep(i/Q(n),j/Q(n))and
        (not ring or max(i,j)<=8 and i+j>0 and ((i%2==j%2==0)or (i-4)**2+(j-4)**2==1))]
def base():
    V={x for s in itertools.combinations(H,3)if(x:=vertex(s))and all(at(x,u)<=0 for u in H)}
    assert len(V)==12
    return [tuple(int(y*36)for y in x) for x in sorted(V) if all((y*36).denominator==1 for y in x)]
P=list(itertools.product(range(3),repeat=2))[1:-1]
C=base()
assert len(C)==12
Z=[(a,b,c,[72+i*a+j*b for i,j in P])for a,b,c in C]
def plus(a,b):return tuple(i+j for i,j in zip(a,b,strict=True))
def mul(a,k):return tuple(k*y for y in a)
def half(A):
    a,b,c=A
    return [mul(a,4),mul(plus(a,b),2),plus(plus(a,c),mul(b,2))]
def subdivide(M):
    for i in [1,-1]:
        T=list(zip(*(half(k[::i])[::i]for k in zip(*M))))
        for j in [1,-1]:
            yield [half(k[::j])[::j]for k in T]
def initial():
    # Twice the row (1, u, v, -u^2-v^2, seven basis values).
    return [[(2,i,j,-2*(int(i==2)+int(j==2)),*(2*int(q==(i,j))for q in P))for j in range(3)]for i in range(3)]
def bern(u):return [(1-u)**2,2*u*(1-u),u*u]
def ev(q):
    u,v=q
    a,b=bern(u),bern(v)
    return (1,u,v,-u*u-v*v,*(a[i]*b[j]for i,j in P))
def check(tree,exactS=None):
    S=pts(tree['sites']);assert len(S)==len(set(S))and all(keep(*x)for x in S)
    if exactS is not None:assert S==exactS
    h=Q(tree['h']);g=Q(tree['g']);t=Q(tree['t']);assert 0<t<=Q(1,100)
    assert tree['type']=='joint'and 0<h<=Q(1,10)and 0<g<=Q(1,10)
    assert (5+t)**2-2*g*g>=25
    A=h+2*g*g/5;B=g*g/5
    w=math.lcm(A.denominator,B.denominator,t.denominator)
    m=int(A*w);r=int(B*w);n=int(t*w)
    rows=[ev(x)for x in S];d=math.lcm(*(Q(z).denominator for row in rows for z in row))
    L=d*2**26;rows=[tuple(int(x*d) for x in row)for row in rows]
    combinations=[]
    for lambdas in tree['rows']:
        a=(0,)*11
        for i,v in lambdas:
            assert 0<=i<len(S)and type(v)is int and v>0
            a=plus(a,mul(rows[i],v))
        combinations.append(a)
    V=dict(tree['leaves']);checked=0;extreme=0;used=set()
    def rec(path,R,i,j,N):
        nonlocal checked,extreme
        if path not in V:
            assert N<2**14
            for k,M in enumerate(subdivide(R)):rec(path+str(k),M,2*i+k//2,2*j+k%2,2*N)
            return
        z=V.pop(path)
        if z=='out':
            cs=[(Q(i+x,N),Q(j+y,N))for x,y in itertools.product(range(2),repeat=2)]
            assert any(all((x-a)**2+(y-b)**2<rad*rad for x,y in cs)for a,b,rad in
               [(Q(1,4),Q(1,4),Q(1,16)),(Q(3,4),Q(1,2),Q(1,12))])
            return
        assert len(z)==9
        for k,(s,l)in zip(z,[(0,0),(2,2),(2,0),(0,2),(1,1),(1,0),(1,2),(0,1),(2,1)]):
            assert 0<=k<len(combinations);used.add(k)
            q=R[s][l];o=q[0]
            b0,b1,b2,b3,*v=[x*L-y*o for x,y in zip(q,combinations[k])]
            # Exact support of one common direction for the whole list, no individual offsets per site.
            for a,b,c,W in Z:
                nominal=2*(36*b3-c*b0+2*a*b1+2*b*b2)
                zmax=sum(abs(p)*m*y for p,y in zip(v,W))
                theta=2*r*max(0,-36*b0-a*b1-b*b2)
                goal=2*n*L*(36*o+a*q[1]+b*q[2])
                assert nominal*w+zmax+theta<=goal,(path,s,l,k)
                checked+=1
        extreme=max(extreme,N)
    rec('',initial(),0,0,1)
    assert not V
    return checked,extreme,len(used)
def idx(x):
    while x:
        a=x&-x;x^=a;yield a.bit_length()-1
def check_minimum(n,V,K):
    assert not 0 in V
    cols=set(sum(1<<j for j,u in enumerate(V)if u>>i&1)for i in range(n))
    cols=[v for v in sorted(cols) if v and all(t==v or v&t!=v for t in cols)]
    R=[sum(1<<i for i,u in enumerate(cols)if u>>j&1)for j in range(len(V))]
    order=sorted(range(len(V)),key=lambda i:R[i].bit_count())
    @cache
    def infeasible(x,d):
        if x==0:return False
        if not d:return True
        y=None;L=0;c=0
        for i in order:
            if x>>i&1 and not L&R[i]:
                if y is None:y=i
                c+=1;L|=R[i]
                if c>d:return True
        C={x&cols[i]for i in idx(R[y])}
        for a in sorted(C,key=int.bit_count,reverse=True):
            if not any(a!=b and a&b==a for b in C) and not infeasible(x^a,d-1):return False
        return True
    assert infeasible((1<<len(V))-1,K-1)
    return len(cols),infeasible.cache_info().currsize
def actual(name,T):
    J=T['chosen'];S=pts(T['menu']);h=Q(T['h']);assert S==menu(ring=name.startswith('Ring'))
    assert Q(T['t'])==Q(1,100)
    A=[];M=2**42
    # At four-bit addresses, homogeneous F and D can be evaluated on the original 3x3 coefficients.
    def weights(u,v):
        x,y=bern(u),bern(v)
        scale=16**4;B=[int(i*j*scale)for i in x for j in y]
        return (scale,int(u*scale),int(v*scale),int((u*u+v*v)*scale),B[1:-1])
    R=[weights(u,v)for u,v in S]
    for q,p,m in T['cuts']:
        a,b,c=map(lambda y:Q(y,M),p[:3])
        assert 0<=a<Q(1,2) and 0<=b<Q(1,2) and 0<c<=Q(1,4)
        assert 4<7-(4+c)/(1+a+b)<Q(19,4)
        assert all(abs(Q(d,M))<=h*(1+i*a/2+j*b/2)for (i,j),d in zip(P,p[3:],strict=True))
        def fail(k):
            w,x,y,s,B=k
            return 2*(p[0]*x+p[1]*y)-M*s-p[2]*w+sum(i*j for i,j in zip(B,p[3:]))>0
        assert m==sum(1<<i for i,v in enumerate(R) if fail(v))
        A.append(m)
        u,v=map(Q,q);assert keep(u,v)
        x,y=bern(u),bern(v)
        E=2*(a*u+b*v)-u*u-v*v-c+sum(Q(d,M)*x[i]*y[j]for (i,j),d in zip(P,p[3:]))
        assert E>Q(1,100)*(1+a*u+b*v)
    if T['failed']:
        if 0 in A: print(name,'even full menu fails')
        else:print(name,'only lower',len(J),check_minimum(len(S),A,len(J)))
        return
    assert all(any(m>>i&1 for i in J)for m in A)
    assert Q(T['proof']['h'])==Q(T['proof']['g'])==h
    up=check(T['proof'],[S[i]for i in J]);lo=check_minimum(len(S),A,len(J))
    print(name,'exact',len(J),'basis checks,max subdivision,distinct multipliers',up,'cuts',len(A),'lower',lo,flush=True)
def run():
    for k in ['Grid512','Grid256','Grid128','Grid32','Grid20','Ring32','Ring50','Ring10']:
        actual(k,load(k))
    tree=load('Bridge45')['proof'];assert len(tree['sites'])==8 and Q(tree['g'])==Q(tree['h'])==Q(1,256) and all((x*32).denominator==1 for p in pts(tree['sites']) for x in p)
    print('5-bit bridge',check(tree))
    for f in ['Layer45','Sharper45']:
        for i,T in enumerate(load(f)):
            key=('A','A','B','B')[i] if f=='Layer45'else ('A','B','A','B')[i]
            n,g=read('Spec45.json')['tables'][key]
            print('seven',key,T['g'],T['h'],T['t'],check(T,[(Q(i,n),Q(j,n))for i,j in g]))
if __name__=='__main__':run()
