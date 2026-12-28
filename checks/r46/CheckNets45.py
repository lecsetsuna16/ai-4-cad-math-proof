"""Validate actual candidate panels from homogeneous control data, not search scores."""
from Verify45 import *
def toInt(R):
    H=pts(R['net']);d=math.lcm(*(v.denominator for p in H for v in p))
    return [tuple(int(k*d)for k in p)for p in H]
def basis(u,v):
    d=math.lcm(u.denominator,v.denominator);x=int(d*u);y=int(d*v)
    def b(i):return ((d-i)**2,2*(d-i)*i,i*i)
    return d,x,y,[i*j for i in b(x)for j in b(y)]
def xyz(C,q):
    d,x,y,T=q
    X,Y,Z,W=[sum(k*m for k,m in zip(T,t))for t in zip(*C)]
    return (1000*d*X-4000*x*W)*d,(1000*d*Y-2000*y*W)*d,1000*d*d*Z-80*x*y*W,d*d*W
def s2(C,q):
    x,y,z,w=xyz(C,basis(*q));return Q(x*x+y*y+z*z,w*w)
def code(R):
    x,y,z,w=map(Q,R['net'][6])
    return [(1000*x/w-4000+Q(3,32))//Q(1,16),(1000*y/w+Q(3,32))//Q(1,16),(1000*z/w-Q(79,32))//Q(5,4)]
def source(R,h,absolute=True):
    a,b,c=[Q(R[k])for k in ('a','b','c')]
    assert 0<=a<Q(1,2)and 0<=b<Q(1,2) and 0<c<=Q(1,4)
    delta=pts(R['delta']);assert len(delta)==7 and all(len(q)==3 and max(map(abs,q))<=h for q in delta)
    N=pts(R['net']);assert len(N)==9 and all(len(p)==4 and p[3]>0 for p in N)
    assert all(N[k][3]==1+(i*a+j*b)/2 for k,(i,j) in enumerate(itertools.product(range(3),repeat=2)))
    if absolute:assert code(R)==[1,1,1]
    C=toInt(R)
    for u,v in itertools.product([Q(0),Q(1,2),Q(1)],repeat=2):
        X,Y,Z0,W=xyz(C,basis(u,v));D=1+a*u+b*v
        S=[bern(u)[i]*bern(v)[j]*(1+(i*a+j*b)/2) for i,j in P]
        L=[sum(x*y for x,y in zip(f,S))for f in zip(*delta)]
        assert Q(X,W)*D==L[0]and Q(Y,W)*D==L[1]
        assert (Q(Z0,W)-5)*D==L[2]+2*(a*u+b*v)-u*u-v*v-c
    assert N[0][2]*1000==5-c
    t=N[-1];z=t[2]*1000/t[3]-80
    assert z==7-(4+c)/(1+a+b)and abs(Q(R['err']))<=Q(5,16)and round(8*(z+Q(R['err'])))==35
    return C
def run():
    W=load('Nets45');coverage={};count=0
    for name in ('Grid512','Grid256','Grid128','Grid32','Grid20','Ring32','Ring50','Ring10'):
        T=load(name);h=Q(T['h']);candidates=pts(T['menu']);B=[basis(u,v)for u,v in candidates]
        A=[r for r in W['complete']if r['case']==name];assert len(A)==len(T['cuts'])
        coverage[name]=[]
        for j,(r,(q,values,mask))in enumerate(zip(A,T['cuts'])):
            assert r['id']==j and r['q']==q and r['cut']==mask
            C=source(r,h,True);used=0
            for k,v in enumerate(B):
                x,y,z,w=xyz(C,v)
                if x*x+y*y+z*z>25*w*w:used|=1<<k
            assert used==mask
            q=tuple(map(Q,q))
            assert keep(*q) and s2(C,q)>Q(501,100)**2
            assert any(Q(k)for p in r['delta']for k in p[:2])
            coverage[name].append(used);count+=len(B)
    s=W['other']
    p,q,j=s['missing'];T=load('Grid20');assert p in T['chosen']
    assert [k for k in T['chosen'] if coverage['Grid20'][j]>>k&1]==[p] and q==T['menu'][p]
    q,r=s['height'];C=source(r,Q(3,50));q=tuple(map(Q,q));P0=load('Ring50')
    D=[xyz(C,basis(*map(Q,P0['menu'][i])))for i in P0['chosen']]
    assert all(0<z<=5*w for x,y,z,w in D)and any(x*x+y*y+z*z>25*w*w for x,y,z,w in D)
    assert keep(*q)and s2(C,q)>Q(501,100)**2
    hi,lo=s['prefix'];loose=s['loose'];other=s['other']
    for i,r in enumerate((hi,lo,loose,other)):
        C=source(r,Q(3,50));x,y,c=map(Q,[r['a'],r['b'],r['c']]);assert x==y
        e=6 if i==2 else 7
        assert Q(1,4)<=x<Q(1,4)+Q(1,2**e)and Q(1,8)<c<=Q(1,4)
        assert int((1-c)*8)==6 and int((1-c)*16)==(12 if i in [0,2]else 13)
        if i in (1,2):assert s2(C,(Q(3,10),)*2)>25
        if i==3:assert c==Q(5,32)and x==Q(1,4) and all(Q(p[2])<=0 for p in r['delta'])
    assert hi['a']==lo['a'] and hi['delta']==lo['delta']
    for j,r in enumerate(s['xyz_cut']):
        source(r,Q(1,20),False);assert [i for i,n in enumerate(code(r))if n!=1]==[(2,0,1)[j]]
    h=Q(3,50);g=h+Q(1,1000);s0=Q(9,16)
    B=(2+g)*(Q(1,4)+Q(1,128))+2*h*(1-s0/2)**3
    m=B*B/2-Q(3,16)+g-h*((1-s0/2)**4+2*s0*(1-s0/2)**3)
    assert m<0 and (5-Q(1,1000))**2+2*h*h<25
    print('actual XYZ sources',len(W['complete']),'full code replays, cone comparisons',count,
          'height relaxation counterexample, deletion, 3 absolute cuts, p7 pass margin',m)
if __name__=='__main__':run()
