"""Independent sheet checker. No dependency on the search/prover, LP or R45 checker."""
from fractions import Fraction as Q
from itertools import product,combinations
from math import lcm
from pathlib import Path
import json,gzip
from EdgeCheck46 import table
if not __debug__:raise RuntimeError('assertions required')
T=Q(501,100)
def load(k):
    return json.loads(gzip.decompress(Path(k+'.json.gz').read_bytes()))
holes=[(Q(1,4),Q(1,4),Q(1,16)),(Q(3,4),Q(1,2),Q(1,12))]
def keep(q):
    x,y=q
    return 0<=x<=1 and 0<=y<=1 and all((x-u)**2+(y-v)**2>=r*r for u,v,r in holes)
def pt(a):return tuple(map(Q,a))
def atlas():
    H=[(0,-1,0,0),(0,1,0,18),(-1,0,0,0),(1,0,0,18),(0,0,-1,0),(0,0,1,9),
       (-3,-3,1,-36),(9,9,-4,252)]
    def det(x,y,z):
        return sum(x[i]*(y[i-2]*z[i-1]-y[i-1]*z[i-2])for i in range(3))
    V=set()
    for rows in combinations(H,3):
        x,y,z,m=zip(*rows);D=det(x,y,z)
        if D:
            p,q,r=Q(det(m,y,z),D),Q(det(x,m,z),D),Q(det(x,y,m),D)
            if all(a*p+b*q+c*r<=d for a,b,c,d in H):
                assert p%1==q%1==r%1==0
                V.add((int(p),int(q),int(r)))
    assert len(V)==12
    return [(a,b,c,[72+i*a+j*b for i,j in list(product(range(3),repeat=2))[1:-1]])for a,b,c in V]
def form(p,r,q,s):
    def univar(x,y):return [(1-x)*(1-y),x+y-2*x*y,x*y]
    u,v=(p+r)/2,(q+s)/2
    return (Q(1),u,v,-p*r-q*s,*[x*y for x in univar(p,r) for y in univar(q,s)][1:-1])
def prove(D,sites,h,g,edge=False):
    assert D['type']=='joint'and Q(D['t'])==Q(1,100)and Q(D['h'])==h and Q(D['g'])==g
    assert sites==list(map(pt,D['sites'])) and all(keep(p)for p in sites)
    assert T*T-2*g*g>=25 and T>5 and 0<=g<=h<=Q(1,10)
    C=atlas();J=g*g/5;H=h+2*J
    scale=lcm(100,J.denominator,H.denominator)
    j=int(J*scale);m=int(H*scale)
    samples=[form(a,a,b,b)for a,b in sites];B=[]
    A=2**26*lcm(*(t.denominator for row in samples for t in row))
    for r in D['rows']:
        y=[0]*11
        for i,v in r:
            assert type(i)==type(v)==int and v>0 and 0<=i<len(sites)
            y=[t+int(w*(A//2**26))*v for t,w in zip(y,samples[i])]
        B.append(y)
    cert=dict(D['leaves']);assert len(cert)==len(D['leaves'])
    def do(path,x,y,n):
        if path not in cert:
            assert n<2**15
            return [sum(v)for v in zip(*(do(path+str(2*i+k),2*x+i,2*y+k,2*n)for i,k in product(range(2),repeat=2)))]
        cell=cert.pop(path)
        if cell=='edge':
            assert edge and any(64*(v+1)<=n and 31*n<=64*w and 64*(w+1)<=33*n for v,w in ((x,y),(y,x)))
            return 0,1,0
        if cell=='out':
            assert any(max((Q(x+i,n)-u)**2+(Q(y+k,n)-v)**2 for i,k in product(range(2),repeat=2))<r*r for u,v,r in holes)
            return 0,0,1
        def args(x,i):
            return Q(x+int(i==2),n),Q(x+int(i!=0),n)
        for (i,k),which in zip([(0,0),(2,2),(2,0),(0,2),(1,1),(1,0),(1,2),(0,1),(2,1)],cell,strict=True):
            assert 0<=which<len(B)
            d=2*n**4
            row=[int(t*d)for t in form(*args(x,i),*args(y,k))]
            a0,u,v,b,*z=[t*A-d*r for t,r in zip(row,B[which])]
            for a,b0,c,w in C:
                Y=36*a0+a*u+b0*v
                f=36*b+2*a*u+2*b0*v-c*a0
                W=36*row[0]+row[1]*a+row[2]*b0
                assert 2*scale*f+m*sum(p*abs(t) for p,t in zip(w,z))+2*j*max(0,-Y)<=2*(scale//100)*W*A
        return 108,0,0
    r=do('',0,0,1);assert not cert
    return r
def net(S,R,q,h,k,full=True):
    a,b,c=[Q(R[v])for v in 'abc'];err=Q(R['err'])
    assert 0<=a<Q(1,2)and 0<=b<Q(1,2)and 0<c<=Q(1,4)
    N=list(map(pt,R['net']));Delta=[(0,0,0)]+list(map(pt,R['delta']))+[(0,0,0)]
    assert len(N)==len(Delta)==9 and all(len(t)==3 for t in Delta)
    for x,y,z in Delta[1:-1]:
        if full:assert abs(z)==h and abs(x)==abs(y)==(h if k else 0)
        assert max(abs(x),abs(y),abs(z))<=h
    X,Y,Z,W=N[6]
    assert -Q(1,32)<=1000*X/W-4000<Q(1,32)and -Q(1,32)<=1000*Y/W<Q(1,32)and Q(119,32)<=1000*Z/W<Q(159,32)
    assert all(t[3]==1+(i*a+j*b)/2 for (i,j),t in zip(product(range(3),repeat=2),N))
    def ev(q):
        u,v=q
        A=lambda x:[(1-x)**2,2*x*(1-x),x*x]
        t=[x*y for x in A(u)for y in A(v)]
        x,y,z,d=[sum(p*b for p,b in zip(col,t))for col in zip(*N)]
        assert d==1+a*u+b*v
        vec=[1000*x-4000*u*d,1000*y-2000*v*d,1000*z-80*u*v*d]
        M=[sum(p*b*n[3] for p,b,n in zip(col,t,N))for col in zip(*Delta)]
        M[2]+=5*d+2*(a*u+b*v)-u*u-v*v-c
        assert M==vec
        return sum(x*x for x in vec)/(d*d)
    for u,v in product([Q(0),Q(1,3),Q(1)],repeat=2):ev((u,v))
    assert abs(err)<=Q(5,16)and round(8*(7-(4+c)/(1+a+b)+err))==35
    assert keep(q)and all(keep(t)for t in S)
    top=max(map(ev,S));assert top<=25 and ev(q)>T*T
    return 25-top,ev(q)-T*T
def run():
    for name in 'AB':
        S=table(name)
        D=load(name+'safe');R=json.loads(Path(name+'-net46.json').read_bytes())
        lo=Q(D['g']);hi=Q(R['h'])
        res=prove(D,S,lo,lo);e=net(S,R['source'],pt(R['site']),hi,2)
        print(name,'initial interval',float(1000*lo),float(1000*hi),res,*map(float,e))
    for r in json.loads(Path('Limits46.json').read_bytes()):
        name=r['name'];k=r['k'];S=table(name)
        lo,hi=pt(r['bracket_um'])
        tree=load(name+'-Tail'+str(k))
        res=prove(tree,S,hi,hi if k else Q(0),True)
        err=net(S,r['source'],pt(r['site']),hi,k)
        print(name,k,'tail',res,'squared margins',*map(float,err))
if __name__=='__main__':run()
