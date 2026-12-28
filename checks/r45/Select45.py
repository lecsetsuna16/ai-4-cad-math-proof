"""Start with the declared addresses, solve minimum set cover and separate by whole admissible panels."""
from Rows45 import *
from time import perf_counter
def bits(x):
    while x:
        v=x&-x;yield v.bit_length()-1;x-=v
def reduce_rows(cuts):
    C=[]
    for c in sorted(cuts,key=lambda x:(x.bit_count(),x)):
        if not any(y&c==y for y in C):C.append(c)
    return C
def mincover(cuts):
    U=(1<<len(cuts))-1
    cols={i:sum(1<<j for j,c in enumerate(cuts)if c>>i&1)for i in sorted({i for c in cuts for i in bits(c)})}
    @lru_cache(None)
    def search(u,b):
        if not u:return ()
        if not b:return
        rem=sorted(bits(u),key=lambda j:cuts[j].bit_count())
        pack=0;used=0
        for j in rem:
            if not cuts[j]&used:
                pack+=1;used|=cuts[j]
        if pack>b:return
        q=rem[0];pool=list(bits(cuts[q]))
        seen=[]
        for i in sorted(pool,key=lambda i:-(cols[i]&u).bit_count()):
            if any(not (cols[i]&u)&~m for m in seen):continue
            seen.append(cols[i])
            r=search(u&~cols[i],b-1)
            if r is not None:return (i,)+r
    for b in range(1+len(cols)):
        x=search(U,b)
        if x is not None:return sorted(x)
    raise ValueError('unresolved')

def menu45():
    # Coarse 1/8 grid + legal 1/16 cardinal points of the active hole. No U/V clipping of the proof.
    return [(F(i,16),F(j,16))for i,j in product(range(9),repeat=2)
        if (i+j and (i%2==j%2==0 or (i-4)**2+(j-4)**2==1) and keep(F(i,16),F(j,16)))]
def full():
    return [(F(i,16),F(j,16))for i,j in product(range(17),repeat=2)if keep(F(i,16),F(j,16))]
U=2**42
def valid(z,h):
    a,b,c,*G=z
    return (0<=min(a,b)and max(a,b)*2<U and 0<c and c*4<=U
      and -3*(a+b)+c+U<0 and 9*(a+b)-4*c-7*U<0 and
      all(2*abs(r)*h.denominator <= h.numerator*(2*U+a*i+b*j) for r,(i,j) in zip(G,P)))
def f(z,p):
    a,b,c,*G=z;I,x,y,s,*B=p
    return 2*(a*x+b*y)-s*U-I*c+sum(r*b for r,b in zip(G,B))
def d(z,p):
    a,b=z[:2];return U*p[0]+a*p[1]+b*p[2]
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def over(z,p,t):return f(z,p)*t.denominator-t.numerator*d(z,p)
anchor=[U//4,U//4,3*U//16]+[0]*7
def propose(x,S,h,R,t,N):
    lam,z=simplex(R,obj(x,float(t)),len(S));z=[round(U*q)for q in z[:10]]
    extra=over(z,x,t)
    if extra<=0:return
    # For a useful separating cut approach the boundary from the failing side.
    low=extra-over(anchor,x,t)
    for a in (F(99,100),F(9,10),F(1,3),F(1,10**6)):
        frac=a*extra/low
        q=[p+(r-p)*frac.numerator//frac.denominator for p,r in zip(z,anchor)]
        if not valid(q,h)or over(q,x,t)<=0 or any(f(q,r)>0 for r in S):continue
        return q,sum(1<<i for i,k in enumerate(N)if f(q,k)>0)
def sites(n=16):
    return [(F(i,n),F(j,n))for i,j in product(range(n*5//8+1),repeat=2)if keep(F(i,n),F(j,n))]
def polish(point,S,h,t,R):
    # Alternating one-variable quadratic maximization only proposes additional witnesses.
    x,y=point;X=[]
    for it in range(5):
        _,z=simplex(R,obj(addr(x,y),float(t)),len(S));z=z+[1.]
        def eval0(q):return dot(obj(addr(*q),float(t)),z)
        def peak(f):
            a,b,c=(f(F(i,2)) for i in range(3));d=2*(a+c-2*b)
            u=(d+a-c)/(2*d)if d<0 else float(c>a)
            return F(round(max(0,min(1,u))*2**18),2**18)
        nx=peak(lambda u:eval0((u,y)));ny=peak(lambda v:eval0((nx,v)))
        if x==nx and y==ny:break
        x,y=nx,ny
        if keep(x,y):X.append((x,y))
        else:
            for i in range(-32,33):
                t0=F(i,32)
                for d in [1,-1]:
                    X.append((F(1,4)+d*(1-t0*t0)/(16*(1+t0*t0)),F(1,4)+t0/(8*(1+t0*t0))))
            break
    return X
def solve(M,h,t,maxit=100,verbose=True,kind='joint'):
    started=perf_counter();N=[addr(*p) for p in M]
    cuts={};log=[];calls=0;failed=None
    for r in range(maxit):
        C=reduce_rows(cuts);assert 0 not in C
        J=mincover(C);S=[N[i]for i in J];sel=[M[i]for i in J]
        R=problem(S,float(h),0)
        old=len(cuts)
        def add(pts):
            nonlocal calls
            for q in pts:
                if not keep(*q):continue
                calls+=1
                p=propose(addr(*q),S,h,R,t,N)
                if p is None:continue
                z,m=p
                if m not in cuts:cuts[m]=[q,z,m]
        add(sites(16))
        log.append([J,len(cuts)-old])
        if verbose:print('round',r,'budget',len(J),'rows',len(C),'new',len(cuts)-old,flush=True)
        if 0 in cuts:
            failed='all witnesses not hit';break
        if len(cuts)==old:
            prover=Prover(sel,h,h,t,kind=kind)
            ans=prover.solve()
            if ans:break
            i,j,u,k,l=prover.worst
            pts=[(F(x,u),F(y,u))for x,y in product(range(i-4,i+9),range(j-4,j+9))]
            add(polish((F(i,u),F(j,u)),S,h,t,R))
            if len(cuts)==old:add(pts)
            if len(cuts)==old:add(sites(32))
            log[-1][1]=len(cuts)-old
            if len(cuts)==old:failed=prover.worst;break
    else:failed='limit'
    K=reduce_rows(cuts)
    print('FINISH',h,t,len(J),J,'cuts',len(K),'total',len(cuts),'LP',calls,'failed',failed,'time',round(perf_counter()-started,2),flush=True)
    return dict(menu=M,h=h,t=t,chosen=J,cuts=[cuts[i]for i in K],steps=log,calls=calls,failed=failed,proof=None if failed else ans)
def save(name,R):
    Path(name+'.json.gz').write_bytes(gzip.compress(json.dumps(R,default=str,separators=(',',':')).encode(),mtime=0))
def run():
    for n in (512,256,128,32,20):
        save("Grid"+str(n),solve(full(),F(1,n),F(1,100),maxit=70,verbose=False))
    for h in [F(1,32),F(3,50),F(1,10)]:
        save("Ring"+str(h.denominator),solve(menu45(),h,F(1,100),maxit=70,verbose=False))
    layers=[]
    for k in ('A','B'):
        for x,y in [(F(1,32),F(1,4096)),(F(1,256),F(1,256))]:
            T=Prover(menu(k),x,y,kind="joint").solve()
            assert T;layers.append(T)
    save("Layer45",layers)
    sharper()
    bridge()
def sharper():
    stronger=[]
    for key,g,h,num in [('A',F(1,32),F(1,4096),940),('B',F(1,32),F(1,4096),913),
                        ('A',F(1,256),F(1,256),986),('B',F(1,256),F(1,256),976)]:
        y=Prover(menu(key),g,h,F(num,100000)).solve()
        assert y;stronger.append(y)
    save('Sharper45',stronger)

def bridge():
    # Fixed local change: try orbits of the last proven 8-site table at the next address depth.
    base=json.loads(gzip.decompress(Path('Grid512.json.gz').read_bytes()))
    S=[full()[i]for i in base['chosen']];proposals=[]
    for p in S:
        if p[0]>p[1]:continue
        for k in [-1,1]:
            v=(p[0]+(F(k,32)if p[0]==p[1]else 0),p[1]+F(k,32))
            X=[v if q==p else v[::-1]if q==p[::-1]else q for q in S]
            if not all(keep(*q)for q in X) or len(set(X))!=len(S):continue
            T=Prover(X,F(1,256),F(1,256),limit=9).solve()
            proposals.append([p,k,bool(T)])
            if T:save('Bridge45',dict(proof=T,log=proposals));return
    raise ValueError('not certified')
if __name__=="__main__":run()
