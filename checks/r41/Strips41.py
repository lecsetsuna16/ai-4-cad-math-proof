"""Offline proposal on a product chart. Dominating witnesses and an independent packing bound."""
from Curved41 import *
from math import floor
def target(b,R,levels=160):
    n=2**b;h=F(4,n)
    paths=[];U=F(0);H=F(5,2*levels)
    for i in range(n):
        x=i*h;Q=[]
        for j in range(5*n//8+1):
            y=j*h-1
            if qualify(x,y):
                Q.append((j,y))
        k=0
        while k<levels:
            t=H*k-1;best=k;who=None
            for j,y in Q:
                if abs(y-t)>F(3,4):continue
                if y<(-1+H*best)-F(3,4):continue
                def valid(end):
                    B=(x-h/2,x+h/2,t,H*end-1)
                    return upper(B,x,y)[2]
                if valid(best+1)>=R*R:continue
                lo,hi=best+1,levels+1
                while hi>lo+1:
                    p=(lo+hi)//2
                    if valid(p)<R*R:lo=p
                    else:hi=p
                best=lo;who=j;u=valid(lo)
                if best==levels:break
            if who==None:return dict(failed=[i,k])
            paths.append((i,who,k,best));U=max(U,u);k=best
    return dict(b=b,radius=str(R),levels=levels,upper_squared=str(U),upper_nm=isqrt(U*10**12//1)+1,
                asks=len(set(p[:2]for p in paths)),paths=paths)
def packing(R):
    # Deterministic packing of actual reference points on one allowed trim.
    # No geometric selection from labels.
    P=[];buckets={}
    for j in range(-16,25):
        for i in range(128):
            x=F(i,32);y=F(j,16)
            if not qualify(x,y):continue
            h,k=circle(x);u,v=circle(y)
            pt=((4+u)*h,(4+u)*k,v)
            key=tuple(floor(t/(2*R))for t in pt)
            near=[p for d in product((-1,0,1),repeat=3)for p in buckets.get(tuple(t+a for t,a in zip(key,d)),[])]
            if all(sum((a-b)**2 for a,b in zip(p,pt))>(2*R)**2 for p in near):
                P.append([i,j]);buckets.setdefault(key,[]).append(pt)
    return P
def run():
    out=[]
    for b,r in [(6,F(2,5)),(7,F(7,20))]:
        s=target(b,r);assert 'failed' not in s
        s['packing']=packing(r)
        print(b,s['asks'],len(s['packing']),s['upper_nm'],flush=True);out.append(s)
    Path('Strips41.json').write_text(json.dumps(out,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
