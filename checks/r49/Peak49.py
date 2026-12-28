"""Offline peak localization with certified complementary coverage."""
from Atlas49 import *
from Bound49 import *
from Tube49 import *
def peakbox(g,flag,segment='all',depth=8):
    T=Trim(g,flag);E=Engine(g);m=E.mn
    best=F(0);winner=[];L={};hot=[]
    def relevant(B):
        a,b,c,d=B
        if segment=='left' and a>=F(1,2):return False
        if segment=='right' and b<=F(1,2):return False
        return True
    def descend(i,s,B,H):
        nonlocal best,winner
        why=T.out(B)
        k=str(i)+'/'+s
        if not relevant(B):L[k]='s';return
        if why:L[k]=why;return
        u=max(upper(p,E.c) for p in H)
        if u<best:L[k]='p';return
        for pt,h in samples(B,H,m):
            v=lower(h,E.c)
            if v>best and T.keep(pt):
                best=v;winner=pt
        if len(s)>=depth:
            hot.append((k,B,u));return
        child=[(max(upper(p,E.c) for p in z),j,box,z)
              for j,(box,z) in enumerate(zip(boxes(B),split(H,m)))]
        for _,j,box,z in sorted(child,reverse=True):descend(i,s+str(j),box,z)
    roots=[(max(upper(p,E.c) for p in h),i,h) for i,h in enumerate(E.hull([]))]
    for _,i,h in sorted(roots,reverse=True):descend(i,'',E.blocks[i],h)
    bounds=[];U=0
    for k,B,v in hot:
        if v<best:L[k]='p';continue
        bounds.append(B);U=max(U,v);L[k]='live'
    region=[f(t) for f,t in zip([min,max,min,max],zip(*bounds))]
    return dict(segment=segment,lo2=best,hi2=U,uv=winner,rect=region,leaves=L)

def proof_suite(G):
    W=worlds(G)
    g=G['M']['chart'];e=Engine(g)
    p=e.proof(g['prefix'],1,F(4716,1000),depth=14,cap=4000)
    assert p['verdict']=='pass'
    # lower source from compatible vertex limits, all sampled at rational rim positions
    x=(F(1,4),F(1,4))+3*(F(1,8)-F(1,65536),)
    K=Trim(g,1);N=actual(g,x)
    def anchor(net):
        return max((sum(v*v for v in delta(g,net,q)),q)
               for q in (ringpoint(K.opt,j,F(i,128)) for j,i in product(range(4),range(128))) if K.keep(q))
    l,q=anchor(N)
    assert l>F(4715,1000)**2
    U=dict(proof=p,x=x,uv=q,lo2=l,hi2=p['hi2'])
    # field-level history certificates
    corners=[]
    for name,x,h in W[:4:2]:
        corners.append(peakbox(fixed(g,x),0,depth=8))
    x=W[2][1]
    g0=fixed(g,x);E=Engine(g0);a,q=anchor(actual(g,x))
    rim=boundary(g0,E.hull([]),E.mn,E.c,E.blocks,1,1,(q,a),10)
    assert not rim['unresolved']
    t=G['T']['chart'];R=Engine(t)
    peaks=[]
    for _,p,h in W[4::2]:
        y=fixed(t,p)
        peaks.append([peakbox(y,h,s,6) for s in ('left','right')])
    table=[]
    for v,h in [('000',None),('1',0),('1',1)]:
        s=('01','01',v)
        table.append(dict(pref=s,cut=h,shallow=R.proof(s,h,5,8,800),proof=R.proof(s,h,5,9,800)))
    assert [r['proof']['verdict'] for r in table]==['reject','reject','pass']
    return dict(central=U,inside=corners,rim=rim,peaks=peaks,restricted=table)
