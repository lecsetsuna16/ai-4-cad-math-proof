"""Recover complete sources for strict/weak inequalities. find/inside adapted
from Unify34. Input: public problem, a selected receipt and a split interval."""
from Batch35 import *
from Intervals35 import *
def find(rows,n):
    if not n:
        return [] if all(b>0 or b==0 and not op for a,b,op in rows) else None
    rest=set();lo=[];hi=[]
    for a,b,op in rows:
        if not a[-1]:rest.add((tuple(a[:-1]),b,op));continue
        # bound x_last by d dot previous + e
        t=(tuple(-v/a[-1] for v in a[:-1]),b/a[-1],op)
        (hi if a[-1]>0 else lo).append(t)
    for (a,b,e),(c,d,f) in product(lo,hi):
        rest.add((tuple(x-y for x,y in zip(a,c)),d-b,e or f))
    x=find(rest,n-1)
    if x is None:return None
    def values(G):
        return [sum(k*t for k,t in zip(a,x))+b for a,b,_ in G]
    l=max(values(lo),default=None);h=min(values(hi),default=None)
    t=(l+h)/2 if l!=None and h!=None else l+1 if l!=None else h-1 if h!=None else F(0)
    x=x+[t]
    assert inside(rows,x)
    return x
def inside(rows,x):
    for a,b,op in rows:
        t=sum(k*v for k,v in zip(a,x))
        if t>b or op and t==b:return False
    return True


def sample(seg):
    x,a,y,b=seg
    if x==y:return x if isinstance(x,F) else None
    k=8
    while enclose(x,k)[1]>=enclose(y,k)[0]:k*=2
    return (enclose(x,k)[1]+enclose(y,k)[0])/2
def lift(P,I,e,R,k,s):
    h=[*P]
    for q,n in zip(R,k):
        (c,b,a,*v),l,r=q
        L,U,st=codeband(l,r,e,n)
        t=qr(c,b,a,s)
        h.extend([(tuple(v),U-t,st),(neg(v),t-L,st)])
    x=find(h,3)
    assert x is not None
    replay=[]
    for q,n in zip(R,k):
        (c,b,a,*v),l,r=q
        y=qr(c,b,a,s)+dot(x,v)
        min0=min(l*y,r*y);max0=max(l*y,r*y)
        assert round(min0-e)<=n<=round(max0+e)
        # closest gain followed by an admissible error
        alpha=max(l,min(r,F(n)/y)) if y else l
        noise=max(-e,min(e,n-alpha*y))
        assert round(alpha*y+noise)==n
        replay.append((y,alpha,noise,n))
    return dict(s=s,t=x,readings=replay)
def pair(args,k):
    P,I,e,R=args
    C,B=model(*args);V=intersect(I,C,B,k)
    assert len(V)>1
    x,y=map(sample,[V[0],V[-1]])
    assert x!=None and y!=None
    return dict(k=k,projection=display(V),origins=[lift(*args,k,t) for t in (x,y)])
def main():
    d=suites();r=load('Trials35.json');Y=load('Sweep35.json')
    Z={}
    for n in ['left','touch']:
        c=r[n]['choice'];A=inputs(d[n],c['points'])
        k=c['isolator']['gap'][0]['report']
        Z[n]=pair(A,tuple(map(int,k)))
    C=next(p['first'][0] for p in Y['base']['table'] if p['first'])
    points,(k,v,P)=C
    A=inputs(d['base'],points)
    z=pair(A,tuple(map(int,k)))
    assert tuple(z['projection'])==P
    Z['different-address']=dict(points=points,evidence=z)
    Z['four']=pair(broken(),(0,0,0,0))
    example=bridge(broken())['gap'][0]['report']
    Z['auto-four']=pair(broken(),example)
    Z['single-touch']=pair(synthetic((1,-2,1),F(9,10)),(1,3,2))
    put('Sources35.json',Z)
    print('replayed',len(Z),'complete pairs')
if __name__=='__main__':main()
