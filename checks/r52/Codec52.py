"""Rational audits of a stated fixed point protocol, including actual rounding before and after inversion."""
from fractions import Fraction as F
from pathlib import Path
from math import comb
from functools import lru_cache
import json,struct
from Inverse52 import tables,one,exact,sparse
from Shell52 import cap,a,b,width,address
def snap(x,n):
    return F(round(x*(1<<n)),1<<n)
def f32(x):
    # binary64 then binary32 is intentional in the display-only probe
    return F(struct.unpack('>f',struct.pack('>f',float(x)))[0])
def mat(A,x):
    return [tuple(sum(c*x[i][k] for i,c in row) for k in range(4)) for row in A]
def weight(x,u,v):
    return x+(u+v)/2
@lru_cache(None)
def decoder():
    d=json.loads((Path(__file__).resolve().parent/'input'/'Proposed52.json').read_bytes())[1]
    N,S,T,A=tables(7,5);n=len(S)
    M=[[(i,F(c,N)) for i,c in row] for row in sparse(A)]
    indexes=[T.index(k) for k in S]
    raw,cond,_=one(7,5)
    single=[[(indexes.index(j),a) for j,a in row] for row in raw]
    k,v,top=exact(d)
    full=[None]*n
    for i,r in d['U']:
        y=[F(0)]*len(M);test=[0]*n;test[i]=1
        for j,(m,h) in enumerate(r):
            y[m]=z=top[j] if i==k else F(h,d['Q'])
            for l,t in M[m]:test[l]-=t*z
        for l,h in enumerate(test):
            if h:
                for t,c in raw[l]:y[t]+=c*h
        assert sum(map(abs,y))<=v[k]
        full[i]=[(j,h) for j,h in enumerate(y) if h]
        full[n-i-1]=[((j+len(T))%len(M),z) for j,z in full[i]]
    for i,t in enumerate(full):
        row=[F(0)]*n
        for l,r in t:
            for j,x in M[l]:row[j]+=r*x
        assert row[i]==1 and sum(map(abs,row))==1
    return M,indexes,single,full,dict(source=F(1),half=cond,both=v[k])
@lru_cache(None)
def nets(skew):
    if not skew:return [cap(s)['H'] for s in (1,-1)]
    # Same geometry, a different gauge with a small minimum. Build by interpolation.
    from Shell51 import net
    from Shell52 import warp,domain,lift
    def variant(k):
        def fun(u,v):
            x,y=domain(k,u,v)
            return lift(warp(x,y,k*(x*x+y*y-F(9,64))/2),(1+u if k>0 else 2-v)**4*weight(F(1,65536),u,v))
        return net(7,5,fun)['H']
    return [variant(s) for s in (1,-1)]
def point(H,u,v):
    K=[comb(7,i)*u**i*(1-u)**(7-i)*comb(5,j)*v**j*(1-v)**(5-j) for i in range(8) for j in range(6)]
    Z=[sum(t*x for t,x in zip(K,row)) for row in zip(*H)]
    return tuple(x/Z[-1] for x in Z[:3])
def move(T,p):
    x,y,z,w=p
    return x+T*w,y,z,w
def bounds(R,Wmin,Wmax,dx=0,control_min=None):
    if Wmin<=R:return dict(status='unknown-weight')
    C=5+abs(dx);e=C*R/(Wmin-R)
    floor=Wmin if control_min is None else control_min
    u,v=[(2*i*C*R+16*R+e*i*(Wmax-floor+2*R))/(Wmin-R) for i in [7,5]]
    L=u+v
    vertical=e/width(a)
    kap=L+(1+b)*vertical
    return dict(status='bounded',E=e,L=L,extension=kap,ambient=kap<F(1,2),normal_sine=2*L if L<F(1,2) else None,
                gap90=F(97827,10**6)-2*e>F(9,100),gap80=F(97827,10**6)-2*e>F(8,100))
def do(mode,n,T=0,skew=False,obs=False,copyout=None,packet=None):
    M,ind,single,both,amp=decoder()
    worlds=nets(skew)
    A=amp[mode];eps=F(1,2<<n);readout=F(1,2<<24)
    Wmin=min(q[3] for f in worlds for q in f);Wmax=max(q[3] for f in worlds for q in f)
    # Source is exact, exact forward map, grid n, exact rational inverse, round decoded records to 40 binary places.
    # Bound the rounded storage at n even if the supplied synthetic source happens to be exactly representable.
    cap_error=A*eps+F(1,2<<40)
    result=bounds(cap_error,Wmin,Wmax,T)
    count=48 if mode!='both' else len(M)
    limit=30 if T else 7
    ret=dict(mode=mode,places=n,T=T,skew=skew,rows_per_face=count,
        bits=2*count*4*(n+limit),bytes=(2*count*4*(n+limit)+7)//8,
        amp=A,eps=eps,coeff=cap_error,Wmin=Wmin,Wmax=Wmax,proof=result)
    # Chart rectangle [-7/8,7/8]^2 contains the full retained annulus, including both loops.
    ret['active_proof']=bounds(cap_error,F(1,22) if skew else Wmin,Wmax,T,Wmin)
    if not obs:return ret
    payload=0
    dif=F(0);stored=F(0);emin=10**6;caps=[];samples=[];mis=[]
    for s,F0 in zip((1,-1),worlds):
        src=[move(T,p) for p in F0]
        act=src if mode=='source' else mat([M[j] for j in ind] if mode=='half' else M,src)
        assert len(act)==count
        H=[tuple(snap(v,n) for v in w) for w in act]
        assert all(-(2**(limit-1))<=x<2**(limit-1) for v in H for x in v)
        stored=max(stored,max(abs(t-r) for j,k in zip(H,act) for t,r in zip(j,k)))
        if packet is not None:
            for h in H:
                for x in h:payload=(payload<<(n+limit))+(int(x*(1<<n))% (1<<(n+limit)))
        Z=H if mode=='source' else mat(single if mode=='half' else both,H)
        Z=[tuple(snap(v,40) for v in w) for w in Z]
        dif=max(dif,max(abs(t-r) for j,k in zip(Z,src) for t,r in zip(j,k)))
        emin=min(emin,min(h[3] for h in Z))
        caps.append([move(-T,p) for p in Z])
        if emin>0:
            for r in [a,b]:
                u,v=address(s,r,F(0))
                P=point(F0,u,v);D=point(caps[-1],u,v)
                # First component is the actual signed discrepancy at the printed seam point
                mis.append(dict(face=s,radius=r,uv=(u,v),diff_um=[(d-p)*1000 for d,p in zip(D,P)]))
                samples.append(max(abs(snap(d+T,24)-(d+T)) for d in D))
    if packet is not None:packet.extend(payload.to_bytes(ret["bytes"],"big"))
    if copyout is not None:copyout.extend(caps)
    assert dif<=cap_error and stored<=eps and max(samples,default=0)<=readout
    ret.update(observed_storage=stored,observed_H=dif,actual_Wmin=emin,readout_max=max(samples,default=None),
               seam=mis,actual_bound=bounds(dif,Wmin,Wmax,T))
    return ret
def main():
    data=[]
    for mode in ['source','half','both']:
        for t,sk in [(0,False),(2**22,False),(0,True)]:
            for n in [16,20,24]:
                data.append(do(mode,n,t,sk,True))
    minima=[]
    for t,sk in [(0,False),(2**22,False),(0,True)]:
        for mode in ['source','half','both']:
            by={}
            for crit in ['gap90','ambient']:
                by[crit]=next((n for n in range(8,72) if do(mode,n,t,sk)['proof'].get(crit)),None)
            by['active']=next((n for n in range(8,72) if do(mode,n,t,sk)['active_proof'].get('ambient')),None)
            minima.append(dict(mode=mode,T=t,skew=sk,first=by))
    points=[point(h,*address(s,a,F(0))) for h,s in zip(nets(False),(1,-1))]
    display=[tuple(f32(v+(2**22 if j==0 else 0)) for j,v in enumerate(z)) for z in points]
    assert display[0]==display[1] and points[0]!=points[1]
    return dict(rows=data,first=minima,float32=dict(true=points,display=display))
if __name__=='__main__':
    M=main()
    for r in M['rows']:
        x=r['proof']
        print(r['mode'],r['T'],int(r['skew']),r['places'],r['bytes'],*[float(x.get(z,0))*k for z,k in [('E',1000),('extension',1)]],x.get('ambient'),float(r['actual_Wmin']),float(r['actual_bound'].get('E',0))*1000,
          float(r['seam'][0]['diff_um'][0]) if r['seam'] else '')
    print(M['first'])
