"""Evaluation side. Export actual shared quadratic nets, collisions and replay cases."""
from Dual42 import *
from math import ceil
def bs(x,k):
    U=[F(0)]*3+[s]*k+[F(1)]*3
    v=[F(a<=x<b or a<b==x==1) for a,b in zip(U,U[1:])]
    for d in (1,2):
        v=[
        (a*(x-U[i])/(U[i+d]-U[i])if U[i+d]!=U[i]else 0)+
        (b*(U[i+d+1]-x)/(U[i+d+1]-U[i+1]) if U[i+d+1]!=U[i+1]else 0)
        for i,(a,b) in enumerate(zip(v,v[1:]))]
    assert sum(v)==1
    return v
def dot(x,y):return sum(t*z for t,z in zip(x,y))
def net(k,fun):
    T=tensor(k)
    I=inv([[a*b for a,b in product(bs(x,k),bs(y,k))] for x,y in T])
    data=[]
    for u,v in T:
        d=D(u,v);data.append([4*u*d,2*v*d,(F(2,25)*u*v+F(fun(u,v))/1000)*d,d])
    H=[apply(t,data)for t in I]
    assert all(isinstance(t,F) for row in H for t in row)
    assert min(h[-1]for h in H)==1
    return H
def response(k,coeff):
    return lambda x,y: dot(row((x,y),k),coeff)
def common(v,w):
    for k in range(15,31):
        t=F(k,5)
        if all(abs(x-t)<=F(1,10) or (abs(x-t)<F(1,5)or(abs(x-t)==F(1,5)and k%2==0)) for x in (v,w)):
            return k
    raise ValueError((v,w))
def pair(k,G,q,slope):
    d=response(k,q)
    low=lambda x,y:F(22,5)+F(1,40)*d(x,y)
    high=lambda x,y:F(22,5)+slope*d(x,y)
    replies=[common(low(*p),high(*p))for p in G]
    return dict(direction=q,small=net(k,low),large=net(k,high),codes=replies)
def attack():
    G=grid(2);P,_=maxvol(1,2);I=[G.index(p)for p in P];V=inv([row(p,1)for p in P]);R=rays(P,G,1)
    # generate probes on the visible trims, search signed support; no imported adversarial coordinates
    trials=[]
    for p in grid(4):
        if not any((p[0]-z)**2+(p[1]-z)**2==F(1,256)for z in (s/2,3*s/2)):continue
        J,it=pivots(apply(row(p,1),V),R,I)
        M=inv([row(G[i],1) for i in J]);v=apply(row(p,1),M)
        signs=[F(1 if x>=0 else -1)for x in v];q=[dot(r,signs)for r in M]
        if max(abs(response(1,q)(*t))for t in G)<=1:
            trials.append((response(1,q)(*p),p,q))
    m,p,q=max(trials);assert m*F(19,50)>F(11,10)
    out=pair(1,G,q,F(19,50))
    out.update(site=p,reach=m,count=len(trials))
    return out
def run():
    P=json.loads(Path('Plan42.json').read_bytes())
    out=dict(collision=attack(),cases=[])
    for k in range(3):
        z=next(y for y in P if y['k']==k and y.get('enough_both'))
        v=next(t for t in z['choices']if t['tag']==z['best']);b=z['b']
        A=[(F(i,2**b),F(j,2**b))for i,j in v['sites']]
        def field(u,v):
            t=(u-F(3,8))**2+(v-F(5,8))**2
            if k:
                t+=max(0,u-s)**2*(1+max(0,v-s)**2)+max(0,s-v)**2
                if k==2:t+=max(0,u-s)*max(0,v-s)/2
            return t/D(u,v)
        Y=[]
        for high in (False,True):
            h=F(28,5) if high else F(9,2)
            fn=lambda x,y:h-field(x,y)/2
            W=net(k,fn)
            codes=[round(5*fn(*a)+(-s if high else s))for a in A]
            Y.append(dict(net=W,source_max=h,codes=codes,noise=(-s if high else s)/5))
        # cardinal omitted row for a true all-but-one identical-response trace
        Z=inv([row(p,k)for p in A])
        pol,safe=None,None
        for j in range(len(A)):
            q=[r[j]for r in Z];fn=response(k,q)
            # measured values: at the omitted site 5.55; at the others 4.5
            vals=[F(9,2)+F(21,20)*fn(*p)for p in grid(4)]
            if min(vals)>F(31,10)and max(vals)<F(59,10):
                pol=q;safe=j;break
        ob=response(k,pol)
        other=net(k,lambda x,y:F(9,2)+F(21,20)*ob(x,y))
        out['cases'].append(dict(k=k,b=b,sites=v['sites'],knots=[0,0,0]+[s]*k+[1,1,1],
                 reference=net(k,lambda x,y:0),truth=Y,omit=safe,bad=other))
        print(k,'omission',safe,'rank',len(Z),'two generated label paths',flush=True)
    print('full-grid collision at',out['collision']['site'],'ratio',out['collision']['reach'])
    Path('Nets42.json').write_text(json.dumps(out,default=str,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
