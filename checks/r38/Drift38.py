"""R37 addendum. Rebuild the restricted physical rows with exact binary fractions and open cells."""
from Table38 import *
from Policy37 import DP
def proof(a,e,D):
    assert a+e>0 and D+a+e>Q(1,2)
    d=min(D,Q(1,2))
    assert d+a+e>Q(1,2) and d+a+e<Q(3,2)
    V=[]
    def install(front,rear,j,k,sign,axis=1):
        # One common actual pair of normalized weight indices, even when
        # both platforms use the same weight. Hold the reference error at zero.
        delta=[Q(0)]*2;noise=[Q(0)]*2
        delta[axis]=sign*a;noise[axis]=sign*e;nu=d*sign
        x,y=tuple((2*i+1+t)/8 for i,t in zip((j,k),delta))
        assert 0<x<1 and 0<y<1 and (int(4*x),int(4*y))==(j,k)
        w=[x/(1-x),y/(1-y)]
        co=[(1+9*w[front])/(1+w[front]),(-1+7*w[rear])/(1+w[rear])]
        r=[round(t+nu+noise[i])for i,t in zip((front,rear),co)]
        assert round(nu)==0 and max(map(abs,co))<=Q(22,5) or round(nu)==0 and max(map(abs,co))>=Q(28,5)
        result=(front,rear,j,k,r[0]-2-2*(j,k)[front],r[1]-2*(j,k)[rear],round(nu))
        assert result[-3:]==(sign*int(front==axis),sign*int(rear==axis),0)
        assert result[-3:] in residual(a,e,D,front==rear)
        V.append(dict(row=result,weight=[x,y],nu=nu,errors=noise,peaks=co))
    for line in [(0,0,1,3,0),(0,0,3,3,0),(0,1,1,2,1),(0,1,1,3,-1),
                 (0,1,2,2,1),(1,0,1,3,0),(1,1,1,2,1)]:install(*line)
    for line in [(1,0,2,1,1),(1,0,3,1,-1)]:install(*line,axis=0)
    for line in [(0,0,0,2,0),(1,0,0,2,0),(0,0,0,3,0),(0,1,0,3,0)]:install(*line)
    return V
def price(m):
    dp=DP(m,serial=True);T=dp.solve()
    lo=min(q[0] for q in T)
    fixed=12;best=None
    P,p=grid(m)
    for mask in range(1<<len(P)):
        if any(P[i]&~mask for i in bitids(mask)):continue
        c=scalar_cost(p,mask)
        if c>=fixed:continue
        cells=[m.all]
        for i in bitids(mask):
            cells=[s&r for s in cells for r in m.parts[i].values()if s&r and not m.stop(s&r)]
        if not cells:fixed,best=c,[m.names[i]for i in bitids(mask)]
    return dict(fixed=fixed,sequential=lo,example=best,n=len(m.worlds))
def run():
    out={}
    for code in ['low','pure','bands','mid','high']:
        s=price(make(code))
        assert (s['fixed'],s['sequential'])==dict(low=(6,5),pure=(7,6),bands=(7,6),mid=(9,8),high=(9,8))[code]
        print(code,s);out[code]=s
    ev=None
    for a,e,d in [('0.04','0.05','0.410000000000000000000001'),('0.4','0.5','0'),
                  ('0.04','0','0.460000000001'),('0','0.05','0.450000001'),
                  ('0','0.000000000000000001','0.51'),('0.000000000000000001','0','1')]:
        t=tuple(map(Q,[a,e,d]));C=proof(*t);rows=[w['row'] for w in C]
        if ev is None:
            ev=rows;out['thirteen']=C
            for n,g in [(7,8),(13,9)]:
                s=price(shell(rows[:n]))
                assert s['fixed']==g and s['sequential']==8;out['sub'+str(n)]=s;print(n,s)
        assert ev==rows
        A,B=[residual(*t,b)for b in [True,False]]
        out[str(t)]=dict(joint=[len(A),len(B)],actual=32*(len(A)+len(B)))
        print(t,len(A),len(B))
    for a,e,d in [('0.4','0.1','0'),('0','0.5','0'),('0','0','0.5'),('0.3','0','0.2')]:
        for same in [False,True]:assert residual(*map(Q,[a,e,d]),same)==((0,0,0),)
    save('Drift38.json',out)
if __name__=='__main__':run()
