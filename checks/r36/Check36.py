"""Independent geometry check. No imports from selection, elimination, or root code.
Interpolates the homogeneous tensor net from surface samples and evaluates it
as a positive-weight patch network. Checks all returned counterexamples."""
import json,math
from fractions import Fraction as F
from pathlib import Path
from itertools import product,combinations
from functools import lru_cache
if not __debug__:raise RuntimeError("enable assertions")
O=F(1);H=F(1,2);Z=F(0)
def read(n):
    def v(x):
        if type(x)==list:return tuple(map(v,x))
        if type(x)==dict:return {k:v(t)for k,t in x.items()}
        if type(x)==str:
            try:return F(x)
            except ValueError:pass
        return x
    return v(json.loads(Path(n+'.json').read_text()))
def save(n,v):Path(n+'.json').write_text(json.dumps(v,indent=1,default=str))
def rounded(x):
    q,r=divmod(x.numerator,x.denominator)
    return q+int(r*2>x.denominator or (r*2==x.denominator and q%2))
def truth(d,s,t):
    x,y=t
    assert -1<=s<=1 and max(abs(x),abs(y))<=1 and abs(x-y)<=d['strip']
    a=d['a'];h=d['b']*s;g=d['g']
    U=a*x+h*y;V=a*y-h*x
    scale=(3*s*s-2-g*g)/(2-2*g*g)
    N=(s+U,s+V,s-U-V,s+scale*(U+V))
    W=tuple(1+(x*i+y*j)*d['weight_unit'] for _,(i,j)in d['profiles'])
    assert min(W)>0
    return N,W
def valid(d):
    R=F(d['rho_um']+d['reserve_um'],d['size_um']);X,Y,r=d['hole']
    return [j for j,(x,_) in enumerate(d['profiles']) if min(x,1-x)>R and
        (min(x+R,max(x-R,X))-X)**2+(min(H+R,max(H-R,Y))-Y)**2>r*r and
        (x+R<d['corner'][0] or H+R<d['corner'][1])]
def nominal(d,s,t,i):
    N,W=truth(d,s,t);return N[i]/W[i]
def test_pair(d,J,x,k):
    s=x['s'];t=x['t'];assert abs(s)>=d['g']
    g=1-F(d['rho_um'],d['size_um'])**2
    for i,y in zip(J,k,strict=True):
        v=nominal(d,s,t,i);a,b=sorted((g*v,v))
        assert rounded(a-d['eta'])<=y<=rounded(b+d['eta'])
def basis(n,x):
    return tuple(math.comb(n,i)*x**i*(1-x)**(n-i)for i in range(n+1))
@lru_cache(None)
def inv(n):
    K=[list(basis(n,F(i,n)))+[F(i==j)for j in range(n+1)]for i in range(n+1)]
    for i in range(n+1):
        v=K[i][i];assert v
        K[i]=[q/v for q in K[i]]
        for j in range(n+1):
            if i!=j:K[j]=[x-K[j][i]*y for x,y in zip(K[j],K[i])]
    return [a[n+1:]for a in K]
def apply(M,V):
    return [tuple(sum(c*v for c,v in zip(row,a)) for a in zip(*V)) for row in M]
def tensor(pts,X,Y):
    return [apply(Y,t)for t in zip(*(apply(X,q)for q in zip(*pts)))]
def homogeneous(d,s,t,u,v):
    N,W=truth(d,s,t)
    w=O;z=(5+s)*max(Z,1-u/d['cap'])**2
    for i,(c,_) in enumerate(d['profiles']):
        q=max(Z,min(O,(d['foot']-abs(u-c))/(d['foot']-d['flat'])))
        phi=q*q*(3-2*q)
        w+=phi*(W[i]-1)
        z+=phi*N[i]*(1-(v-H)**2)
    return (10**5*u*w,10**5*v*w,(3200*(u-H)**2+1300*(v-H)**2)*w+z,w)
def reconstruct(d,s,t):
    cuts=sorted({Z,O,d['cap']}|{x+j*r for x,_ in d['profiles'] for j in (-1,1)for r in (d['flat'],d['foot'])})
    blocks=[]
    for l,r in zip(cuts,cuts[1:]):
        pts=[[homogeneous(d,s,t,l+F(i,5)*(r-l),F(j,2))for j in range(3)]for i in range(6)]
        net=tensor(pts,inv(5),inv(2))
        assert len(net)==6 and len(net[0])==3 and all(a[-1]>0 for g in net for a in g)
        if blocks:assert blocks[-1][-1]==net[0]
        for u,v in [(F(1,7),F(2,3)),(H,H),(F(9,10),F(1,13))]:
            assert tensor(net,[basis(5,u)],[basis(2,v)])[0][0]==homogeneous(d,s,t,l+u*(r-l),v)
        blocks.append(net)
    C=max(a[-1]for q in blocks for g in q for a in g)
    lattice=[blocks[0][0]]+[g for N in blocks for g in N[1:]]
    lattice=[[tuple(x/C for x in pt) for pt in g] for g in lattice]
    assert max(a[-1]for g in lattice for a in g)==1
    true=[]
    for i,(x,_) in enumerate(d['profiles']):
        m=next(j for j in range(len(cuts)-1) if cuts[j]<=x<=cuts[j+1])
        h=tensor(lattice[5*m:5*m+6],[basis(5,(x-cuts[m])/(cuts[m+1]-cuts[m]))],[basis(2,H)])[0][0]
        y=h[2]/h[3]-3200*(x-H)**2
        assert y==nominal(d,s,t,i);true.append(y)
    return dict(s=s,t=t,degree=[5,2],unique_x_knots=cuts,multiplicity=[6]+[5]*(len(cuts)-2)+[6],
                y_knots=[0,0,0,1,1,1],homogeneous=lattice,values=true)
def base(d):
    Q=read('Choice36');quick=read('Short36')
    assert list(Q['active'])==valid(d)==[0,1,2,3]
    assert tuple(Q['choice'])==tuple(quick['choice'])==(0,1,2)
    for t in Q['runs']:
        if t['common']:
            a,b=t['pair']['real'];k=t['pair']['k']
            assert a['s']<=-d['g'] and b['s']>=d['g']
            for x in (a,b):test_pair(d,t['profiles'],x,k)
    for t in quick['tests']:
        for s,x in t.get('obstruction') or []:
            assert all(nominal(d,s,x,i)==0 for i in t['ids'])
    for j,i in product(range(4),repeat=2):
        S=tuple(sorted({i,j}))
        pair=next(t['obstruction']for t in quick['tests'] if t['ids']==S)
        assert pair[0][0]<=-d['g'] and pair[1][0]>=d['g']
    # The four-position set is sufficient but may have a disconnected full projection.
    K=(-1,-1,2,2)
    for s,u,v in [(-F(2,5),-F(3,4),-F(3,4)),(F(3,20),-H,-F(11,20))]:
        for i,k in enumerate(K):
            y=nominal(d,s,(u,v),i); assert rounded(min(y+d['eta'],max(y-d['eta'],F(k))))==k
    # At s=0 row 4 has raw numerator 59/32 times the third.
    assert F(59,32)*F(145,100)*F(127,128)*(1-F(1,10**6))>F(255,100)*F(129,128)
    out=[]
    for sig in [-O,O]:
        s=sig;t=(F(580,641),F(420,641)) if s<0 else (-F(420,641),-F(580,641))
        V=reconstruct(d,s,t)
        assert all(V['values'][i]==0 for i in (0,1,3))
        assert V['values'][2]*sig>2
        out.append(V)
    save('Nets36',out)
    print('two independent homogeneous nets',len(out[0]['homogeneous']),len(out[0]['homogeneous'][0]),[v['values'] for v in out])
def improve(d):
    # Same paid measurements. Center all denominators on one of the three.
    a,b=d['a'],d['b'];q=F(d['rho_um'],d['size_um'])
    assert (a,b)==(F(5,4),O/5) and d['strip']==F(3,2) and d['weight_unit']==O/512
    assert [p[1]for p in d['profiles']][:3]==[(1,2),(2,1),(1,3)]
    assert d['eta']==F(9,100)
    assert (1+a+b)*F(512,509)+d['eta']<F(7,2)
    assert (1+2*a)*F(128,127)+d['eta']<F(9,2)
    err=(3+F(10,512))*(H+d['eta'])+(3*d['strip']+4)/512+q*q*(3+4*a+2*b)
    assert err<3*d['g']
    print('post-freeze 90 nm error',err,'gap',3*d['g']-err)
    return err
def variants():
    D=read('Fixtures36');T=read('Cases36')
    for key,d in D.items():
        if key=='outside':
            assert F(d['rho_um'],d['size_um'])>d['flat'];continue
        proof=T[key]['proof'];assert list(proof['legal'])==valid(d)
        for t in proof['tests']:
            if t.get('obstruction'):
                for s,x in t['obstruction']:
                    assert all(nominal(d,s,x,i)==0 for i in t['ids'])
            if t.get('proof'):
                assert t['ids']==(0,1,2) and t['proof']['coeff']==(1,1,1)
                R=F(d['rho_um'],d['size_um'])
                M=0
                for (_,p),K in zip(d['profiles'],[1+d['a']+abs(d['b']),1+d['a']+abs(d['b']),1+2*d['a']]):
                    z=sum(p)*d['weight_unit']
                    M+=H+d['eta']+(z+R*R)*K/(1-z)
                assert M<3*d['g']
    for sig in [-1,1]:
        s=sig*D['coarser']['g']
        assert all(rounded(nominal(D['coarser'],s,(Z,Z),i)-sig*F(1,10))==0 for i in range(4))
    save('Post36',dict(err=improve(D['near']),g=D['near']['g']))
    print('PASS variants, strict collision, all legal addresses')
if __name__=='__main__':base(read('Panel36'));variants()
