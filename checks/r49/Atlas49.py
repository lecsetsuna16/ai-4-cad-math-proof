"""Lossless rational atlas, edge-use loops, exact chart operations and regression cases."""
from Cases49 import *
from Trial49 import unseen

def topology(g):
    P=list(map(vec,g['trim']['ccw']))
    E=list(map(vec,g['trim']['cw']))
    if g['trim']['option']:E.append(vec(g['trim']['option']))
    assert all(line(a,b,z)>=0 for a,b in edges(P) for z in P)
    # check strict containment by exact support, and disjoint boxes as a sufficient check
    for j,(x,y,r,s) in enumerate(E):
        assert r>0 and s>0
        for a,b in edges(P):
            val=line(a,b,(x,y))
            assert val>0 and val**2>((b[1]-a[1])*r)**2+((b[0]-a[0])*s)**2
        for u,v,m,n in E[:j]:
            assert abs(x-u)>r+m or abs(y-v)>s+n or (m==n and r==s and (x-u)**2+(y-v)**2>(m+r)**2)
    def form(i,data,exact):
        return dict(id=i,orientation='ccw' if i=='L0' else 'cw',exists=exact,
           uses=[dict(edge=i+'.E'+str(k),start=i+'.V'+str(k),end=i+'.V'+str((k+1)%len(data)),
                  homogeneous_uv=z,xyz='registered_face_composition') for k,z in enumerate(data)])
    L=[form('L0',[[(*a,1),(*b,1)] for a,b in edges(P)],True)]
    for i,e in enumerate(E):
        opt=i==len(g['trim']['cw'])
        L.append(form('Lo' if opt else 'L'+str(1+i),conic(e),'flag' if opt else True))
    return dict(face='F1',registration='identity',unit='mm',offset='um',ordered_axes=['u','v'],
        orientation=1,retained_boundary=True,loops=L,stage='S',later_stages={'B':'unknown','F':'unknown'},
        semantics='unknown',historical_operations='unknown',topology='one_open_face',
        control_order='i_outer_j_inner',knot_rule='expanded_clamped',prefix_domain='[0,1)',
        representation='terms[mask] = coefficient of product of drivers selected by mask, homogeneous w*XYZ_um,w')

def insert(g,t):
    # insert one simple fresh U knot, keeping original drivers as aliases
    z=dict(g);K=vec(g['knots'][0]);p=g['deg'][0]
    assert 0<t<1 and t not in K
    k=max(i for i,v in enumerate(K) if v<t)
    n=len(K)-p-1;m=len(g['knots'][1])-g['deg'][1]-1
    def curve(Y):
        A=list(map(vec,Y));B=[]
        for i,j in product(range(n+1),range(m)):
            if i<=k-p:B.append(A[i*m+j])
            elif i>=k+1:B.append(A[(i-1)*m+j])
            else:
                r=(t-K[i])/(K[i+p]-K[i])
                B.append(tuple(a*(1-r)+b*r for a,b in zip(A[(i-1)*m+j],A[i*m+j])))
        return B
    z['knots']=[K[:k+1]+(t,)+K[k+1:],g['knots'][1]]
    z['terms']={q:curve(M) for q,M in g['terms'].items()}
    return z
def gauge(g,k):
    assert k>0
    return dict(g,terms={m:[tuple(k*v for v in vec(h)) for h in M] for m,M in g['terms'].items()})
def meta(t):
    K=[knots([t]),knots([1-t])]
    ref=[[i,j,0,F(3,4) if i==1 else 1] for i,j in product(range(4),repeat=2)]
    return flat({},[[i,j,F(8,1000) if i==1 else 0,w] for i,j,_,w in ref],square,[],K=K,ref=ref)
def oldcorners():
    jobs=json.loads((ROOT/'calibration/Controls48.json').read_bytes())
    examples=[]
    for idx,j in enumerate(jobs):
        alt=(7,1,1,7) if not idx else (1,1,6,1)
        for pt in [(F(1,8),)*4,tuple(F(x,8) for x in alt)]:
            r=list(map(vec,j['net']))
            def value(p):return sum(F(a)*prod(x**l for x,l in zip(pt,i)) for i,a in p)
            g=flat({},[[x,y,z+value(p)/1000,w] for (x,y,z,w),p in zip(r,j['dz_um'])],
                   square,[(*vec(r),F(r[-1])) for r in j['holes']],ref=r)
            examples.append(g)
    return examples
def define():
    return {k:dict(chart=g,atlas=topology(g)) for k,g in [('M',calibration()),('T',unseen())]}
def worlds(G):
    raw=json.loads((ROOT/'calibration/private_oracle.json').read_bytes())
    w=[]
    for i,v in enumerate(raw):
        x=vec(v['drivers'])
        assert actual(G['M']['chart'],x)==[list(vec(a)) for a in v['poles_mm_w']]
        w.append(('M',x,int(v['central_cut'])))
    for s in [F(1,8),F(1,2),F(7,8)]:
        for h in (0,1):w.append(('T',(F(3,8),F(5,16),s),h))
    return w
def tests():
    samples=[interior(x,y,z,r) for x,y,z,r in [(0,0,11,0),(0,0,12,0),(3,4,11,0),
               (0,0,12,F(1,8)),(0,0,12,F(3,22)),(0,0,12,F(3,20))]]
    return samples+oldcorners()+[meta(t) for t in (F(1,4),F(3,4))]
