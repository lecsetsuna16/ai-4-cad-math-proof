"""Independent rational bounds. Read-only verification of all published certificates."""
from AuditNet50 import *
from AuditSeam50 import proof_ratio,audit_seam,circle_test

def unit(q,t):
    x=(1-t*t)/(1+t*t);y=-2*t/(1+t*t)
    return ((x,y),(y,-x),(-x,-y),(-y,x))[q]
def epoint(E,a,t):
    x,y,r,s=E;u,w=unit(a,t)
    return x+r*u,y+s*w
def direct_sag(E,j,l,r,G):
    a,b=unit(j,l);c,d=unit(j,r);A=E[2]*G[0];B=E[3]*G[1]
    h=1+a*c+b*d;L=((a+c)/A)**2+((b+d)/B)**2
    return (root(2*h,False,20)-h)/root(L,True,20),(root(2*h,True,20)-h)/root(L,False,20)
@lru_cache(None)
def rule(E,j,l,r):
    # A homogeneous parametric quadratic via three-point interpolation.
    H=[]
    for t in [l,(l+r)/2,r]:
        x,y=epoint(E,j,t);z=1+t*t
        H.append((x*z,y*z,z))
    return proof_ratio(geom.recover(H,2))
def adjacent(B,A,C):
    return all(min(A[i],C[i])<=B[2*i+1] and max(A[i],C[i])>=B[2*i] for i in (0,1))
def stripboxes(B):
    a,b,c,d=B
    for k in range(16):
        # Two nested quadtree levels, each digit orders y first.
        i=(k//4%2)*2+k%2;j=k//8*2+k%4//2
        yield (a+(b-a)*i/4,a+(b-a)*(i+1)/4,c+(d-c)*j/4,c+(d-c)*(j+1)/4)
def bands(d,k,g,method):
    Q=rd('Tube');Z=get(d,'Tiles');data=[]
    if k=='R':return (F(32,7),F(5,2)),F(21,32),[(knotboxes(g)[0],F(17,1000),F(0),F(0))]
    gkey=k[0];reg=Q[gkey]['registered']['blocks']
    for i,B in enumerate(knotboxes(g)):
        _,u,w=v(reg[i]['cap']);J=root((u/4000)**2+(w/2000)**2)
        R=max(F(z['blocks'][i]['cap'][0]) for z in Q['T']['at_depth3']) if k.startswith('T4') else F(0)
        if method=='mixed_root':
            x=min(R,max(F(z[i][0]) for z in Z['full']))
            data.append((B,J,R,x))
        elif method.startswith('mixed_'):
            for box,t in zip(stripboxes(B),Z['tiled'][i],strict=True):
                x,y=v(t)
                data.append((box,J,min(R,y),min(R,x)))
        else:data.append((B,J,R,F(0)))
    return (F(4),F(2)),1-max(t[1] for t in data),data
def parse(s):
    it=iter(s)
    def go(a,b):
        bit=next(it)
        assert bit in '01'
        yield a,b,int(bit)
        if bit=='1':
            yield from go(a,(a+b)/2);yield from go((a+b)/2,b)
    yield from go(F(0),F(1))
    assert next(it,None) is None
def hessian(g,B,limits):
    H=restriction(g,g['points'],B)
    X=eu(H[0]);M=[tuple(a-b*p[3] for a,b in zip(p,X))+(p[3],) for p in H]
    R=root(max(norm2(eu(x)) for x in M))
    def diff(row):return [sub(y,x) for x,y in zip(row,row[1:])]
    def bounds(i,j):
        A=[M[k:k+3] for k in [0,3,6]]
        for _ in range(j):A=[diff(y) for y in A]
        for _ in range(i):A=list(zip(*(diff(y) for y in zip(*A))))
        f=(2 if i else 1)*(2 if j else 1)/((B[1]-B[0])**i*(B[3]-B[2])**j)
        return (root(max(norm2(p[:3])*f*f for row in A for p in row)),max(abs(p[3])*f for row in A for p in row))
    h=min(a[-1] for a in H);C=[bounds(1,0),bounds(0,1)]
    L=[(a+b*R)/h for a,b in C]
    for (i,j),cap in zip([(0,0),(0,1),(1,1)],limits):
        a,b=bounds(2-i-j,i+j)
        assert F(cap)*h>=a+b*R+L[i]*C[j][1]+L[j]*C[i][1]
def checklines(d,panels):
    for k,y in get(d,'XYZLines').items():
        g=panels[k];G,_,D=bands(d,k,g,'local');H=y['H']
        for B,(a,z) in zip(knotboxes(g),H,strict=True):
            assert B==v(a);hessian(g,B,z)
        for p in y['plans']:
            n=0
            for t,s in enumerate(p['trees']):
                j=t%4;E=g['holes'][t//4]
                for l,r,split in parse(s):
                    if split:continue
                    n+=1
                    a,b=epoint(E,j,l),epoint(E,j,r);du,dv=map(abs,sub(b,a))
                    h=max(F(z[0])*du**2+2*F(z[1])*du*dv+F(z[2])*dv**2 for B,z in H if adjacent(v(B),a,b))
                    L=max(J for B,J,_,_ in D if adjacent(B,a,b))
                    y0=1000*(L+F(1001,1000))*direct_sag(E,j,l,r,G)[1]
                    assert y0<=F(p['lift_only']) and y0+125*h<=F(p['upper'])<=F(p['tolerance'])
            assert n==p['n']
    print('PASS: nine spatial polyline budgets (independent derivative difference nets).')
def audit(d,panels):
    rows=list(csv.DictReader((d/'Costs50.csv').read_text().splitlines()))
    trees=get(d,'Trees')
    Q={r['row']:F(r['radius']) for r in get(d,'Rounding')['T4'] if 'row' in r}
    fl={r['row']:r for r in get(d,'Flips')}
    assert len(trees)==len(rows)==30
    total=0
    for i,(u,row) in enumerate(zip(trees,rows)):
        k=u['case'];g=panels[k[0]];method=row['rule']
        G,beta,D=bands(d,k,g,method)
        charge=Q.get(i,F(0))
        goal=F(row['tau_um']) if row['tau_um'] else None
        if goal:assert goal==F(u['tolerance'])+charge and F(u['total_upper_um'])+charge<=goal
        r0=max(z[2] for z in D)
        assert r0<=F(u['total_upper_um'])
        n=0;needed=4*len(g['holes']);upper=lower=F(0);seen=set();polys=[[] for _ in g['holes']]
        assert len(u['trees'])==4*len(g['holes'])
        for j,code in enumerate(u['trees']):
            E=g['holes'][j//4];r0b=min(E[2]*G[0],E[3]*G[1])**2/max(E[2]*G[0],E[3]*G[1])
            for l,r,internal in parse(code):
                x=j%4
                a,b=epoint(E,x,l),epoint(E,x,r)
                lo,hi=direct_sag(E,x,l,r,G)
                if not goal:assert rule(E,x,l,r)==(not internal)
                eligible=[z for z in D if method=='global' or adjacent(z[0],a,b)]
                J,R,X=map(max,zip(*(z[1:] for z in eligible)))
                def cap(s,up):
                    t=1000*s;w=R+t*(J+F(1001,1000))
                    if method.startswith('mixed'):
                        w=min(w,root(R*R+F(1002,1000)*t*t+2*t*(X+F(45,1000)*R),up,17)+J*t)
                    return w
                foot=min(lo,r0b)*1000*beta-charge
                if internal:
                    if goal:
                        assert cap(lo,False)+charge>goal
                        if foot>goal:
                            # Every ancestor is a necessary split as well.
                            if (r-l)<1:
                                k2=(r-l)*2;st=(l//k2)*k2
                                assert (j,st,st+k2) in seen
                            needed+=1;seen.add((j,l,r))
                    continue
                n+=1;polys[j//4].append(a)
                assert cap(hi,True)<=F(u['total_upper_um']) and hi<=F(u['chord_sag_mm'])
                upper=max(upper,cap(hi,True));lower=max(lower,foot)
        assert lower>=F(u['geometry_lower_um']) and F(row['cap_um'])==F(u['total_upper_um'])+charge
        assert n==u['n']==int(row['hole_chords']) and [len(p) for p in polys]==u['per_hole']
        assert len(wire(polys))==int(row['polygon_B']) and len(wire(u))==int(row['proof_B'])
        assert 2*n-4*len(g['holes'])==int(row['tree_bits'])
        if goal:assert needed==u['lower_count']==int(row['necessary'])
        if i in fl:
            a=v(fl[i]['uv'])
            assert geom.kept(rd('Regression')[4]['chart'],0,a)==False
            z=geom.deviation(rd('Regression')[4]['chart'],(),a)
            assert z[0]==z[1]==0 and z[2]==F(fl[i]['z_um'])>5
            w=polys[-1];edges=list(zip(w,w[1:]+w[:1]))
            assert any((a[0]-x[0])*(y[1]-x[1])==(a[1]-x[1])*(y[0]-x[0]) and
                min(x[0],y[0])<=a[0]<=max(x[0],y[0]) and min(x[1],y[1])<=a[1]<=max(x[1],y[1]) for x,y in edges)
        total+=n
    print('PASS: 30 trim trees,',total,'segments, certified lower counts and 4 exact label flips.',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    d=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evidence'
    circle_test();P=sourcecheck(d)
    audit_seam(d,P)
    checklines(d,P)
    audit(d,P)
