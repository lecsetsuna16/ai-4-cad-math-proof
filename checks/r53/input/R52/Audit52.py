"""Independent exact verifier for the supplied small cases. No generator or search modules."""
from pathlib import Path
from fractions import Fraction as Q
from math import lcm,comb
from itertools import product
from collections import Counter,defaultdict
from functools import lru_cache
import sys,json,time
home=Path(__file__).resolve().parent
root=home/'evidence' if len(sys.argv)==1 else Path(sys.argv[1])
def load(s):return json.loads((root/(s+'52.json')).read_bytes())
def V(x):return tuple(map(Q,x))
def B(d,x):return [comb(d,i)*x**i*(1-x)**(d-i) for i in range(d+1)]
def proj(H):return tuple(u/H[-1] for u in H[:-1])
def join(P,w):return tuple(sum(a*b for a,b in zip(v,w)) for v in zip(*P))
def curve(c,t):
    assert V(c['breaks'])==(0,1) and len(c['H'])==1+c['deg'] and all(Q(v[-1])>0 for v in c['H'])
    return proj(join(map(V,c['H']),B(c['deg'],t)))
def val(net,u,v,p=7,q=5):
    return join(net,[a*b for a in B(p,u) for b in B(q,v)])
def phi(x,y,z):
    X=y*y/2+z
    return X,y,X*X/4-x
def arc(j,t):
    a,b=(1-t*t)/(1+t*t),2*t/(1+t*t)
    return [(a,b),(-b,a),(-a,-b),(b,-a)][j]
def xy(k,u,v):return ((4*u/(1+u)-1,2*v-1) if k==0 else (2*u-1,2*v/(2-v)-1))
def uv(k,x,y):return ((1+x)/(3-x),(1+y)/2) if k==0 else ((1+x)/2,2*(1+y)/(3+y))
def h(r):return r*r/2-Q(9,128)
def lattice(d):return [Q(j,d) for j in range(d+1)]
def native(f):
    net=list(map(V,f['H']));assert min(t[3] for t in net)>0
    return net
def capcheck(H,k,sk):
    for u,v in product(lattice(7),lattice(5)):
        x,y=xy(k,u,v)
        w=(1+u if k==0 else 2-v)**4*(Q(1,65536)+(u+v)/2 if sk else 1+u*v/4)
        p=phi(x,y,(1-2*k)*(x*x/2+y*y/2-Q(9,128)))
        assert val(H,u,v)==tuple(z*w for z in (*p,1))
def checknet():
    g=load('Network');E=g['edges'];Z=g['vertices'];f=g['faces'];angles=defaultdict(dict)
    assert len(f)==4 and len(E)==18 and len(Z)==16 and len(set(map(V,Z.values())))==16
    rr=[Q(1,2),Q(7,8)];c=['north','south'];d=['inner','outer']
    for k,name in enumerate(c):
        f0=f[name];assert len(f0['loops'])==2 and f0['sense']==1-2*k
        assert f0['deg']==[7,5] and all(V(t)==(0,1) for t in f0['breaks'])
        capcheck(native(f0),k,False)
    sample=lattice(16)
    for h0,name in enumerate(d):
        r=rr[h0];w=f[name];A=native(w)
        assert w['deg']==[9,2] and len(A)==108 and w['periodic_u'] and len(w['loops'])==1
        assert V(w['breaks'][0])==tuple(lattice(4)) and V(w['breaks'][1])==(0,1)
        assert w['sense']==2*h0-1
        for j in range(4):
            for s,t in product(lattice(9),lattice(2)):
                x,y=arc(j,s);p=phi(r*x,r*y,(2*t-1)*h(r));D=(1-Q(15,16)*s)*(1+s*s)**4
                assert val((A+A)[27*j:27*j+30],s,t,9,2)==tuple(D*u for u in (*p,1))
        for li,L in enumerate(w['loops']):
            assert len(L)==10
    U=defaultdict(list)
    for name,F in f.items():
        for l,L in enumerate(F['loops']):
            pc=L[-1];prev=None;seen=set()
            for A in L:
                s,n,t=A['sign'],A['edge'],A['pc'];p=pc['edge']
                assert s in (-1,1) and (n,s) not in seen;seen.add((n,s))
                i=int(s<0);o=int(pc['sign']>0);at=E[n]['ends'][i]
                assert at==E[p]['ends'][o] and curve(pc['pc'],Q(o))==curve(t,Q(i))
                assert p not in angles[at];angles[at][p]=n
                pc=A;U[n].append(s)
                assert V(Z[at])==curve(E[n]['space'],Q(i))
                if n.endswith('seam'):
                    assert name in d and n==name+'seam' and t['deg']==1
                    assert E[n]['space']['deg']==2
                    for u in sample:
                        assert curve(t,u)==(int(s==F['sense']),u)
                        R=rr[d.index(name)]
                        assert curve(E[n]['space'],u)==phi(R,Q(0),(2*u-1)*h(R))
                    continue
                j=int(n[-1]);m=int(n.startswith('outer'));k=int('south' in n)
                assert n==d[m]+c[k]+str(j) and E[n]['space']['deg']==8
                assert (name==c[k] and l==1-m and t['deg']==4 and s==(1-2*k)*(2*m-1)) or (
                    name==d[m] and t['deg']==1 and s==(2*k-1)*(2*m-1))
                for u in sample:
                    x,y=[rr[m]*a for a in arc(j,u)]
                    assert curve(t,u)==(uv(k,x,y) if name in c else ((j+u)/4,1-k))
                    assert curve(E[n]['space'],u)==phi(x,y,(1-2*k)*h(rr[m]))
    assert len(U)==18 and all(sorted(a)==[-1,1] for a in U.values()) and set(angles)==set(Z)
    for D in angles.values():
        a=next(iter(D))
        while a in D:a=D.pop(a)
        assert not D
    print('native topology, orientations and all rational charts verified')
    return [native(f[k]) for k in c]
def check_prior():
    z=load('Prior');x,y=V(z['xy']);m=1+x*x/10+y*y/20;G=(16*x*(1-x)*y*(1-y))**3
    r=sum((t/(c*m)-3/t+3/(1-t))**2 for t,c in [(x,5),(y,10)])
    lo,hi=V(z['critical'])
    assert hi==m/G and lo==hi*(1-r/48) and Q('1.03725071449')<lo<hi<Q('1.03725071450')
    assert lo>Q('1.0372') and hi<Q('1.0374')
    for a in z['cases']:
        p=Q('0.496');q=Q('0.498')
        assert Q(a['off_um'])==1000*(1+p*p/10+q*q/20-Q(a['A'])*(16*p*q*(1-p)*(1-q))**3)
def choose(n,t):return comb(n,t) if 0<=t<=n else 0
def matrix(p,q):
    n=p+q
    def rows():
        for i in range(n+1):
            for j in range(n-i+1):
                d=comb(n,i)*comb(n-i,j)
                yield [(k,Q(z,d)) for k,(a,b) in enumerate(product(range(p+1),range(q+1))) if
                    (z:=comb(p,a)*comb(q,b)*choose(p-a,j-b)*choose(q-b,i-a))]
    S=list(rows());N=(p+1)*(q+1)
    return S+[[(N-i-1,a) for i,a in r] for r in S]
def rowtest(A,r,k,n):
    L=[Q(0)]*n;L[k]=-1
    for j,t in r:
        for i,h in A[j]:L[i]+=t*h
    return sum(map(abs,L))
def inverse():
    d=json.loads((home/'input/Proposed52.json').read_bytes())
    for z,g in zip(load('Inverse'),d,strict=True):
        p,q=z['p'],z['q'];A=matrix(p,q);N=z['source'];k=z['index']
        X=V(z['dual']);v=Q(z['opt'])
        assert X[k]==v and max(abs(sum(X[j]*c for j,c in r)) for r in A)<=1
        rr=[(j,Q(t)) for j,t in z['decoder']]
        assert sum(abs(t) for j,t in rr)==v and not rowtest(A,rr,k,N)
        # Alternative integer denominators for the original matrix, no pseudoinverse here.
        den=comb(p+q,p);R=[[(i,int(c*den)) for i,c in r] for r in A]
        assert all(sum(c for i,c in r)==den for r in R)
        rho=Q(z['rho']);b=g['scale']
        assert max(sum(abs(val) for val in diff(R,q0,i,N,b*den)) for i,q0 in enumerate(g['B']))==rho*b*den
        H=Q(max(sum(map(abs,r)) for r in g['B']),b)/(1-rho)
        assert H==Q(z['hi0']) and rho<1
        R0=max(g['B'],key=lambda r:sum(map(abs,r)))
        y=[sum((int(t>0)-int(t<0))*b for t,b in zip(R0,r)) for r in g['B']]
        assert Q(max(map(abs,y)),max(abs(sum(y[j]*h for j,h in u)) for u in A))==Q(z['lo0'])
        S=set()
        for i,proposal in g['U']:
            a,b0=divmod(i,q+1)
            S.update([i,N-1-i])
            if p==q:S.update([b0*(q+1)+a,N-1-b0*(q+1)-a])
            if i!=k:
                D=[(j,Q(t,g['Q'])) for j,t in proposal]
                assert sum(abs(t) for j,t in D)+H*rowtest(A,D,i,N)<v
        assert len(S)==N
        sub=[i for i,(a,b0) in enumerate((a,b) for a in range(p+q+1) for b in range(p+q+1-a)) if a<=p and b0<=q]
        Z=[]
        for j,r in enumerate(sub):
            v0=[Q(j==i) for i in range(N)]
            for i,t in A[r]:
                if i!=j:v0=[x-t*y for x,y in zip(v0,Z[i])]
                else:h=t
            Z.append([x/h for x in v0])
        h0=list(map(lambda w:sum(map(abs,w)),Z))
        assert max(h0)==Q(z['single']) and max(map(min,h0,h0[::-1]))==Q(z['choose'])
        print(p,q,'dual/primal match',v)
def diff(R,q0,i,N,n):
    L=[0]*N;L[i]=-n
    for t,row in zip(q0,R,strict=True):
        for j,c in row:L[j]+=c*t
    return L
@lru_cache(None)
def blossom(p,m,D):
    # direct symmetric multi-affine expansion at m/D and (m+1)/D
    rows=[]
    for i in range(p+1):
        c=[1]
        for t in [m]*(p-i)+[m+1]*i:
            c=[(D-t)*x+t*y for x,y in zip(c+[0],[0]+c)]
        rows.append(c)
    return rows
def cell(path):
    return int('0'+''.join(str(int(k)//2) for k in path),2),int('0'+''.join(str(int(k)%2) for k in path),2),2**len(path)
def local(net,s):
    i,j,D=cell(s)
    A=[tuple(sum(k*u for k,u in zip(row,v)) for v in zip(*net[l::6])) for row in blossom(7,i,D) for l in range(6)]
    return [tuple(sum(k*u for k,u in zip(row,v)) for v in zip(*A[l:l+6])) for l in range(0,len(A),6) for row in blossom(5,j,D)]
def outside(k,s):
    i,j,D=cell(s)
    a,b=xy(k,Q(i,D),Q(j,D));x,y=xy(k,Q(i+1,D),Q(j+1,D))
    return max(a*a,x*x)+max(b*b,y*y)<Q(1,4) or max(a,0,-x)**2+max(b,0,-y)**2>Q(49,64)
def cover(H):
    D=lcm(*(x.denominator for net in H for h in net for x in h))
    old=[[tuple(int(D*t) for t in z) for z in v] for v in H]
    @lru_cache(None)
    def restrict(k,s):return local(old[k],s)
    for r in load('Covers'):
        seq=iter(r['tree']);cap=[];miss=[];cut=0;d=Q(r['delta']);m=0
        def go(s,t):
            nonlocal cut,m
            a=next(seq)
            if a=='.':
                assert len(t)<r['limit']
                for j in '0123':
                    if len(s)==len(t):go(s+j,t)
                    else:go(s,t+j)
            elif a=='?':miss.append([s,t])
            elif a in 'xy':
                assert r['trim'] and (outside(0,s) if a=='x' else outside(1,t));cut+=1
            else:
                j,o=divmod(ord(a)-65,2);u=[h*(-1)**o for h in r['directions'][j]]
                assert j>=0 and sum(map(abs,u))
                def span(k,s):
                    return [Q(a*u[0]+b*u[1]+c*u[2],w) for a,b,c,w in restrict(k,s)]
                gap=min(span(0,s))-max(span(1,t))
                assert gap>0
                cap.append(gap**2/sum(x*x for x in u));m+=1
        go('','')
        assert next(seq,None)==None and min(cap)>d*d and miss==r['unresolved']
        assert (r['certified2']==None if miss else Q(r['certified2'])==min(cap))
        assert cut==r['leaves'].get('trim',0) and len(r['tree'])==r['visits']
        print('direct blossom',d,len(r['directions']),len(cap),cut,len(miss))

@lru_cache(None)
def inv(n):
    rows=[B(n,u)+[Q(i==j) for j in range(n+1)] for i,u in enumerate(lattice(n) if n else [0])]
    for i in range(n+1):
        rows[i]=[a/rows[i][i] for a in rows[i]]
        for j in range(n+1):
            if i!=j:rows[j]=[a-rows[j][i]*b for a,b in zip(rows[j],rows[i])]
    return [v[n+1:] for v in rows]
def coefficients(p,q,f):
    A=[[f(s,t) for t in (lattice(q) if q else [0])] for s in lattice(p)]
    H=[[join(z,row) for row in inv(q)] for z in A]
    return [join([z[j] for z in H],row) for row in inv(p) for j in range(q+1)]
def collar():
    for z in load('Collar'):
        R=Q(1,2) if z['side']=='inner' else Q(7,8)
        i=1 if R==Q(1,2) else -1;sg=z['cap'];w=Q(z['width']);M=2**z['depth']
        def row(s,m):
            j=s//M
            def fn(t,u):
                q=(s%M+t)/M
                c,d=arc(j,q);r=R+(u*i*w if m==0 else 0)
                X=sg*(h(r)-(u*w if m==1 else 0))+r*r*d*d/2
                if m==2:
                    g=2*R/(1+q*q);du,dv,dz=-g*d,g*c,0
                elif m==1:du,dv,dz=0,0,sg
                else:du,dv,dz=i*c,i*d,sg*i*r
                dx=dz+r*d*dv
                L=(1+q*q)**[4,2,5][m]
                return (dx*L,dv*L,(X*dx/2-du)*L,L)
            return coefficients(*[(8,3),(4,1),(10,0)][m],fn)
        A=[[row(j,m) for m in range(3)] for j in range(4*M)]
        assert len(z['pairs'])==len(A)
        for j,p in enumerate(z['pairs']):
            assert len(p)==2
            for k,(g,v) in enumerate(p):
                for block in [A[j],A[(j+1)%len(A)]]:
                    for m,a in enumerate(block):
                        for X,Y,Z,W in a:
                            assert W>0 and (X*g[0]+Y*g[1]+Z*g[2])*(-1 if m==2 and k else 1)>=sum(map(abs,g))*Q(v)*W>0
        print('collar',z['side'],sg,len(A),z['minimum'])
def readwire(src):
    z=load('Decoder');A=matrix(7,5)
    skew=[]
    for k,net in enumerate(src):
        def variant(u,v):
            w=(Q(1,65536)+(u+v)/2)/(1+u*v/4)
            return tuple(h*w for h in val(net,u,v))
        skew.append(coefficients(7,5,variant))
        capcheck(skew[-1],k,True)
    transforms={'both':(A,z['full']),'half':([A[j] for j in z['indices']],z['single'])}
    for key,(D,L) in transforms.items():
        assert len(L)==48
        assert all(not rowtest(D,[(i,Q(c)) for i,c in row],j,48) for j,row in enumerate(L))
        assert max(sum(abs(Q(c)) for i,c in row) for row in L)==Q(load('Inverse')[1]['opt' if key=='both' else 'single'])
    results={}
    for idx,r in enumerate(load('Codec')['rows']):
        if 'payload' not in r:continue
        T=r['T'];n=r['places'];mode=r['mode']
        raw=(root/r['payload']).read_bytes()
        bits=''.join(format(v,'08b') for v in raw)
        size=n+(30 if T else 7)
        P=[]
        for i in range(0,len(bits),size):
            u=int(bits[i:i+size],2)
            P.append(Q(u-(1<<size)*int(u>=2**(size-1)),2**n))
        def apply(D,f):
            return [tuple(sum(Q(t)*f[i][j] for i,t in row) for j in range(4)) for row in D]
        decoded=[];original=src if not r['skew'] else skew
        for k,H in enumerate(original):
            world=[(x+T*w,y,u,w) for x,y,u,w in H]
            g=world if mode=='source' else apply(transforms[mode][0],world)
            Z=[V(P[i:i+4]) for i in range(0,4*len(g),4)]
            P=P[4*len(g):]
            assert all(round(a*2**n)==b*2**n for l,t in zip(g,Z) for a,b in zip(l,t))
            if mode!='source':Z=apply(transforms[mode][1],Z)
            Z=[tuple(Q(round(x*2**40),2**40) for x in t) for t in Z]
            decoded.append([(x-T*w,y,z0,w) for x,y,z0,w in Z])
        assert not P and min(t[-1] for f in decoded for t in f)>0
        results[mode,n,T,r['skew']]=original,decoded
    print('payloads round-trip',len(results))
    return results
def crosscheck(U):
    for r in load('Crossing'):
        C=U[r['mode'],r['places'],r['translated'],False][1]
        assert [[V(w) for w in rows] for rows in r['decoded_local']]==C
        z=r['proof'];x,u,v=V(z['center']);t=Q(z['fixed_v']);h0=Q(z['radius'])
        for k,(a,b) in enumerate([(x,t),(u,v)]):
            l,m=xy(k,a-h0,b-h0);p,q=xy(k,a+h0,b+h0)
            assert max(l,-p,0)**2+max(m,-q,0)**2>Q(1,4)
            assert max(l*l,p*p)+max(m*m,q*q)<Q(49,64)
        def num(A,B):
            return tuple(a*B[3]-b*A[3] for a,b in zip(A[:3],B[:3]))
        Q0=val(C[0],x,t);Q1=val(C[1],u,v)
        def derivative(c,d,x,y):
            if d==0:return val([tuple(7*(b-a) for a,b in zip(l,r)) for l,r in zip(c,c[6:])],x,y,6,5)
            return val([tuple(5*(b-a) for a,b in zip(l,r)) for j,(l,r) in enumerate(zip(c,c[1:])) if j%6!=5],x,y,7,4)
        def times(x,y):
            return tuple(x[i]*y[j]-x[j]*y[i] for i,j in [(1,2),(2,0),(0,1)])
        def dot(x,y):return sum(a*b for a,b in zip(x,y))
        D=[num(derivative(C[0],0,x,t),Q1),num(Q0,derivative(C[1],0,u,v)),num(Q0,derivative(C[1],1,u,v))]
        J=[times(D[i],D[j]) for i,j in [(1,2),(2,0),(0,1)]]
        det=abs(dot(J[0],D[0]));assert det>0
        e=max(abs(dot(row,num(Q0,Q1))) for row in J)/det
        M=max(abs(a) for P,T in product(*C) for a in num(P,T))
        k=max(sum(map(abs,row)) for row in J)*1764*M*h0/det
        assert k==Q(z['lipschitz']) and e==Q(z['defect']) and e+h0*k<h0
        print('transverse zero',r['mode'],float(e/h0+k))
def transfers(U):
    for z in load('Delta'):
        if not z['joint_ok']:continue
        key=z['mode'],z['n'],z['T'],z['skew']
        src,D=U[key];E=L=Q(0)
        for k,cert in enumerate(z['scope']):
            q=iter(cert['tree'])
            den=lcm(*(u.denominator for v in src[k]+D[k] for u in v))
            M=[tuple(int(a*den) for a in h) for h in D[k]]
            A=[tuple(int((x-y)*den) for x,y in zip(f,g)) for f,g in zip(D[k],src[k])]
            def confirm(s):
                nonlocal L,E
                c=next(q);i,j,d=cell(s)
                if c=='.':
                    for a in '0123':confirm(s+a)
                elif c=='x':
                    x,y=xy(k,Q(i,d),Q(j,d));u,v=xy(k,Q(i+1,d),Q(j+1,d))
                    assert max(x,y,-u,-v)>Q(7,8)
                else:
                    B=local(M,s);C=local(A,s);lo=min(h[-1] for h in B);assert lo>0
                    def norm(v):return 2*max(map(abs,v[:3]))+3*abs(v[3])
                    e=Q(max(map(norm,C)),lo);E=max(E,e);l=0
                    for step,n in [(6,7),(1,5)]:
                        ids=[i for i in range(48-step) if step!=1 or i%6!=5]
                        p=max(norm([x-y for x,y in zip(C[i],C[i+step])]) for i in ids)
                        w=max(abs(B[i+step][3]-B[i][3]) for i in ids)
                        l+=((p+w*e)*d*n+16*max(abs(x[3]) for x in C))/lo
                    L=max(L,l)
            confirm('');assert next(q,None)==None
        assert (E,L)==(Q(z['uniform']),Q(z['derivative']))
        assert L+Q(240,7)*E<Q(1,2) and Q(97827,10**6)-2*E>Q(9,100)
        print('synchronized bound',key,float(E)*1000)
def check():
    if not __debug__:raise RuntimeError('enable assertions')
    a=time.perf_counter()
    check_prior();S=checknet();inverse();cover(S);collar()
    U=readwire(S);crosscheck(U);transfers(U)
    print('independent audit PASS',round(time.perf_counter()-a,3))
if __name__=='__main__':check()
