"""Public, registered rational graph. Four instrument addresses, two independent
shared positive weight ratios. Search uses only the declared geometry and protocol."""
from Param36 import *
import sys
O=Q(1);H=Q(1,2);Z=Q()
def geometry(d):
    a,b,g=d['a'],d['b'],d['g']
    assert 0<g<1 and a>0 and b>0 and d['tau']==5 and 0<d['strip']<=2 and d['weight_unit']>0
    q=(O,);A=((a,),(Z,b));B=((Z,-b),(a,))
    R=tuple(add(x,y)for x,y in zip(A,B));p=3*H/(1-g*g);ell=(-O-p*g*g,Z,p)
    return [A,B,tuple(scale(x,-1)for x in R),tuple(mul(x,ell)for x in R)]
def bern(p,l,h):
    # On l+(h-l)u, coefficients in the Bernstein basis.
    n=len(p)-1
    if n<0:return [Z]
    C=math.comb
    m=[sum(p[j]*C(j,i)*l**(j-i) for j in range(i,n+1))*(h-l)**i for i in range(n+1)]
    return [sum(m[i]*Q(C(k,i),C(n,i))for i in range(k+1))for k in range(n+1)]
def certify(r,D):
    W=1-sum(map(abs,D));assert W>0
    bound=Q(0);gap=Q(1000)
    for x,y in product((-1,1),repeat=2):
        N=add((Z,O),scale(r[0],x),scale(r[1],y))
        w=1+D[0]*x+D[1]*y
        for j in range(-16,16):
            l=Q(j,16);h=l+O/16
            B=bern(N,l,h)
            bound=max(bound,max(map(abs,B))/w)
            for sign in (1,-1):
                gap=min(gap,min(bern(add((5*w,w),scale(N,sign)),l,h)))
    assert gap>0
    return dict(den=W,ratio=bound,peak_slack=gap)
def build(d):
    P=[row([(i,),(j,)],(w,))for i,j,w in
       [(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,-1,d['strip']),(-1,1,d['strip'])]]
    t=d['flat'];w=d['foot'];c=d['cap'];r=Q(d['rho_um'],d['size_um']);delta=r+Q(d['reserve_um'],d['size_um'])
    assert 0<c and 0<=r<=t<w and d['eta']>=0 and d['reserve_um']>=0
    G=1-r*r
    ox,oy,R=d['hole'];cx,cy=d['corner']
    assert 0<R<min(ox,oy,1-ox,1-oy) and min(cx,cy)>0
    prev=c;pool=[];cert=[];active=[]
    for j,((x,dv),f) in enumerate(zip(d['profiles'],geometry(d),strict=True)):
        assert prev<=x-w and x+w<=1;prev=x+w
        valid=(min(x,1-x,H)>delta and (x+delta<cx or H+delta<cy) and
               max(Z,abs(x-ox)-delta)**2+max(Z,abs(H-oy)-delta)**2>R*R)
        D=tuple(z*d['weight_unit']for z in dv)
        C=certify(f,D);C.update(site=(x,H),legal=valid,D=D,A=f);cert.append(C)
        if not valid:continue
        J=(C['ratio']+d['eta']+H)//1
        codes={k:make_band((0,1),f,D,G,O,k,d['eta'])for k in range(-J,J+1)}
        active.append(j);pool.append(codes)
    return P,pool,active,cert
def solve(d,prune=True):
    P,B,A,cert=build(d)
    S=Solver(P,B,g=d['g'],marks=(0,),prune=prune)
    runs=[];cache={};chosen=None;tree=None
    for j in range(1,len(B)+1):
        for ids in combinations(range(len(B)),j):
            t=S.report(ids);addr=tuple(A[i]for i in ids);t['profiles']=addr
            if not t['common'] and chosen is None:
                chosen=addr;_,_,tree=S.search(ids,True)
            if j==3:
                cache[symbols(addr)]={symbols(k):S.Y.display(v) for k,v in S.flat(ids).items() if v}
            runs.append(t)
    z=dict(active=A,proofs=cert,stats=S.info,runs=runs,choice=chosen,prefix_decoder=tree,intervals=cache)
    return z,S
def receive(obj,history):
    if not obj['choice']:return 'no-guarantee'
    for i in range(len(history)+1):
        u=obj['prefix_decoder'].get(symbols(history[:i]))
        if u:return u
    if len(history)>=len(obj['choice']):return 'incompatible'
    q=obj['choice'][len(history)]
    return ('measure',q,obj['proofs'][int(q)]['site'])
def main():
    if len(sys.argv)>1 and sys.argv[1]=='--use':
        print(receive(read('Choice36.json'),tuple(map(int,sys.argv[2:]))));return
    d=read(sys.argv[1]if len(sys.argv)>1 else 'Panel36.json')
    obj,s=solve(d)
    # For a separated four-position set the redundant last row can still
    # put holes in the exact projection. Preserve the actual split codes.
    if len(obj['active'])==4:
        holes={}
        for k,v in s.flat((0,1,2,3)).items():
            if len(s.Y.display(v))>1:holes[symbols(k)]=s.Y.display(v)
        obj['four_holes']=holes
    save('Choice36.json',obj)
    print(obj['stats'],'first guarantee',obj['choice'])
    for t in obj['runs']:
        print(t['profiles'],t['universe'],t['reachable'],len(t['common']),len(t['endpoint_common']),t['broken'],t['adaptive_steps'])
if __name__=='__main__':main()
