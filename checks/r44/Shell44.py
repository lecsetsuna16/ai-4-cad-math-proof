"""Construct actual 3 by 3 homogeneous panels and legal retained peak witnesses."""
from Atlas44 import *
import gzip
def net(z):
    a,b,c=z
    A=[]
    for i,j in product(range(3),repeat=2):
        u=F(i,2);v=F(j,2);u2=int(i==2);v2=int(j==2)
        w=1+a*u+b*v
        wZ=F(2,25)*(u*v+a*u2*v+b*u*v2)+(5*w+2*a*u+2*b*v-u2-v2-c)/1000
        A.append([4*(u+a*u2+b*u*v),2*(v+a*u*v+b*v2),wZ,w])
    return A
def value(z,p):
    a,b,c=z;x,y=p
    return 5+(2*a*x+2*b*y-x*x-y*y-c)/(1+a*x+b*y)
def encode(z,depths):
    a,b,c=z
    return [v*2**j//1 for v,j in zip((a,b,1-c),depths)]
def ok(z):
    s=primitive([*z,1])
    return all(slack(s,n)>0 or (not strict and slack(s,n)==0)for n,strict in H)
def at(z,m,n=1):return rad(primitive([*z,1]),m,n)
def reals(v):return tuple(F(t,v[3])for t in v[:3])
def rim(r,t):return (F(1,4)+r*(1-t*t)/(1+t*t),F(1,4)+2*r*t/(1+t*t))
def to_point(z,m,n):
    a,b,c=z;u=a*(1-F(m,2*n));v=b*(1-F(m,2*n))
    if legal(u,v) and value(z,(u,v))>5+F(m,n):return u,v
    # A dense rational circle chart, refined until a direct strict inequality holds.
    o=F(1,4);x=abs(u-o);y=abs(v-o);q=x*x+y*y
    for j in (16,32,64,128,256,512):
        r=F(math.isqrt((q.numerator<<(2*j))//q.denominator),2**j)
        l=rim(F(1,16),y/(x+r) if x+r else F(1))
        p=(l[0] if u>=o else 2*o-l[0],l[1] if v>=o else 2*o-l[1])
        if legal(*p) and value(z,p)>5+F(m,n):return p
    raise ValueError('no rational retained witness')
def run():
    T=json.loads(Path('Fine44.json').read_bytes());N=[]
    def add(k,z,witness=None):
        assert ok(z)
        rec=dict(key=k,z=z,homogeneous=net(z),initial=encode(z,[1,1,2]),oldReply=35,
                 oldError=F(35,8)-value(z,(1,1)))
        assert rec['initial']==[0,0,3]
        # If necessary move inside the odd-code bin, preserving the bounded error.
        rec['oldError']=min(F(5,16),max(-F(5,16),rec['oldError']))
        assert round(8*(value(z,(1,1))+rec['oldError']))==35
        if witness:
            m,n=witness;p=to_point(z,m,n);rec.update(witness=p,reading=value(z,p),excessAbove=F(m,n))
        N.append(rec)
    for i,trial in enumerate(T):
        t=F(trial['t'])
        for k,z in enumerate(trial['lower']):
            add('fine-%d-%d'%(i,k),reals(z),(t.numerator,t.denominator))
    # A pair not eliminated even by all three-bit conditions.
    g=(F(1,4),F(1,4),F(1,8))
    fail=(F(1,4),F(1,4),F(7,64))
    add('base-good',g);add('all-grid-bad',fail,(1,100))
    assert at(g,0)<=0 and at(fail,1,100)>0
    assert all(value(fail,q)<=5 for q in Q)
    # Each piece of paid data really cuts the remaining prior.
    cuts=[(F(9,16),F(1,8),F(3,16)),(F(1,8),F(9,16),F(3,16)),(F(5,16),F(5,16),F(1,2)),(F(1,8),F(1,8),F(1,8))]
    for j,z in enumerate(cuts):
        codes=encode(z,[1,1,2])
        failed=[i for i,(q,y)in enumerate(zip(codes,[0,0,3]))if q!=y]
        if not 4<value(z,(1,1))<F(19,4):failed.append(3)
        assert failed==[j]
    h=F(31,256);p=F(1,4)+F(1,2048)-F(1,2**18)
    A=[(p,p,h+F(1,2**20)),(p,p,h+F(1,512)),(F(1,4),F(1,4),h+F(1,1024)),
       (F(1,4),F(1,4),h),(F(1,4),F(1,4),h-F(1,512))]
    for i,z in enumerate(A):
        add('paid'+str(i),z,(1,2048)if i in (0,4)else None)
    assert at(A[3],0)==0
    assert all(at(A[i],-1,2048)<=0 for i in (1,2))
    assert all(encode(z,(11,11,7))==[512,512,112] for z in A)
    assert A[0][:2]==A[1][:2] and encode(A[0],(11,11,9))==encode(A[1],(11,11,9))
    assert encode(A[0],(11,11,10))==encode(A[2],(11,11,10))
    assert encode(A[2],(12,12,7))==encode(A[4],(12,12,7))
    endpoint=[]
    for k in (11,12):
        a=F(1,4)+F(1,2**k)
        R=(a,a,h);ok1=at(R,1,2048)<=0
        assert ok1==(k==12) and at((a,a,h+F(1,2048)),1,2048)<0
        endpoint.append([k,ok1,scale(primitive((*R,1)))])
    # Correlated prior: c = (a+b)/2 - 1/8 - r^2 - delta
    o=F(1,4);r=F(1,16);d=F(1,2048)
    L=[(1,0),(-F(3,5),F(4,5)),(-F(3,5),-F(4,5)),(-1,0)]
    points=[(o+r*x,o+r*y) for x,y in L]
    for i,j in combinations(range(3),2):
        a,b=[o-F(1,64)*(x+y)for x,y in zip(L[i],L[j])]
        v=(a,b,(a+b)/2-F(1,8)-r*r-d)
        assert all(value(v,points[k])<5 for k in (i,j))
        add('joined'+str(i)+str(j),v,(0,1))
    # Two actual interior peaks, not one prescribed argmax.
    active=[]
    for a,b in [(F(1,8),F(3,8)),(F(3,8),F(3,16)),(F(1,4),F(7,16))]:
        t=F(1,32);s=1-t/2;c=s*s*(a*a+b*b)-t;z=(a,b,c)
        assert ok(z)and legal(s*a,s*b) and at(z,1,32)==0
        assert value(z,(s*a,s*b))==5+t
        active.append([len(N),s*a,s*b]);add('moving'+str(len(active)),z,(0,1))
    # Two disjoint open danger disks rule out one continuous position for tolerance 1/16.
    for swap in range(2):
        z=(F(0),F(9,20),F(3,25)) if not swap else (F(9,20),F(0),F(3,25))
        add('packing'+str(swap),z,(1,16))
    for case in ('Free','Grid'):
        for j,v in enumerate(json.loads(Path(case+'44.json').read_bytes())['lower']):
            add(case+str(j),reals(v),(1,100))
    Path('Shell44.json.gz').write_bytes(gzip.compress(json.dumps(dict(nets=N,oldCuts=cuts,
        oneBit=endpoint,triple=points,mobile=active),default=str,separators=(',',':')).encode(),mtime=0))
    print('full actual control nets',len(N),'old cuts',len(cuts),'p11/12',endpoint,'moving maxima',active)
if __name__=='__main__':run()
