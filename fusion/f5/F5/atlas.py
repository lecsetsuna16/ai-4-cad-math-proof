"""Exact conversion of a verified two-circle domain. All coordinates in the actual UV chart."""
from algebra import *
from roots import power_curve
ONE={(0,0):O};X={(1,0):O};Y={(0,1):O}
def lin(a,b,t):return plus(times(ONE,a),times(t,b-a))
def tables(P,m):
    T=[ONE]
    for j in range(m):T.append(prod2(T[-1],P))
    return T
def pull(F0,U,V,W,p,q):
    a,b,c=tables(U,p),tables(V,q),tables(W,p+q)
    res=[{}for i in F0]
    for i,j in set().union(*(f.keys() for f in F0)):
        M=prod2(prod2(a[i],b[j]),c[p+q-i-j])
        for k,f in enumerate(F0):
            if (i,j) in f:res[k]=plus(res[k],times(M,f[i,j]))
    return res
def rot(x,y,k):
    return [(x,y),(times(y,-1),x),(times(x,-1),times(y,-1)),(y,times(x,-1))][k]
def circle(loop):
    req(all(x['kind']=='arc'for x in loop),'not_circular_family')
    C={(tuple(map(F,t['center'])),F(t['radius']))for t in loop}
    req(len(C)==1,'not_one_circle')
    return C.pop()
def tangent(base,P,ci,r):
    # A local tangency obstruction under the identity XY projection in mm.
    if not all(f[0]==prod2(X,f[-1])and f[1]==prod2(Y,f[-1]) for f in P.values()):return None
    for e in base['jumps']:
        if e['order'] in (None,0):continue
        k=e['axis'];u=e['at'];v=ci[1-k];l,h=e['span']
        if abs(u-ci[k])!=r or not l<v<h:continue
        if any(sum(z*v**(i if k else j)for i,j,z in lead)for lead in e['lead']):
            return dict(axis=k,point=[v,u]if k else [u,v],order=e['order'],index=e['index'])
def radial(base,P,A,inp):
    if A['status']!='certified' or base['status']['continuous']!='proved':return dict(status='unknown',reason='domain_or_graph')
    if len(inp.get('loops')or[])!=2:return dict(status='unknown',reason='need_two_circles')
    try:
        contours=sorted([circle(loop) for loop in inp['loops']],key=lambda t:t[1])
    except ValueError:return dict(status='unknown',reason='not_circular_family')
    (ci,r),(co,R)=contours
    if not(0<r<R and sum((x-y)**2 for x,y in zip(co,ci))<(R-r)**2):
        return dict(status='unknown',reason='not_strictly_nested')
    obstruction=tangent(base,P,ci,r)
    if obstruction:return dict(status='impossible',scope='finite_regular_analytic_quads',tangent=obstruction)
    p,q=base['degree'];n=p+q
    C=[lin(x,y,X)for x,y in zip(ci,co)];S=lin(r,R,X)
    M=[];fail=[]
    for k in range(4):
        B=[]
        for dim,axis in enumerate((base['U'],base['V'])):
            coords=[c[dim]+h*z for c,h in contours for z in [(1,0,-1,0)[(j-dim)%4] for j in (k,k+1)]]
            l,h=min(coords),max(coords)
            I=next((i for i in range(len(axis)-1) if axis[i]<=l<h<=axis[i+1]),None)
            if I is None:
                fail.append(dict(quadrant=k,axis=dim,range=[l,h],inside=[t for t in axis[1:-1] if l<t<h]))
            B.append(I)
        if None not in B:M.append(B)
    if fail:
        from ruled import ruled
        alternate=ruled(base,P,ci,r,co,R)
        if alternate is not None:return dict(alternate,radial_crossed=fail)
        return dict(status='unknown',scope='one_source_span_per_quadrant',crossed=fail)
    nets=[]
    for sync in [False,True]:
        lane=[]
        T=plus(times(Y,F(2,3)),times(prod2(Y,Y),O/3)) if sync else Y
        W=plus(ONE,prod2(T,T))
        cs=minus(ONE,prod2(T,T));sn=times(T,2)
        d=4*n+3 if sync else 2*n
        if sync:
            b=O/2**n
            gauge={(0,j):a for j,a in enumerate(power([O,O,b*(1+F(4*n,9)),b],O))}
        for k,B in enumerate(M):
            dx,dy=rot(cs,sn,k)
            U,V=[plus(prod2(c,W),prod2(S,a))for c,a in zip(C,(dx,dy))]
            H=pull(P[tuple(B)],U,V,W,p,q)
            if sync:H=[prod2(a,gauge)for a in H]
            controls=grid(H,[Z,O,Z,O],n,d)
            lane.append(dict(rotation=k,source=B,H=controls,min_weight=min(h[-1]for h in controls)))
        seam=[]
        for k,net in enumerate(lane):
            eq=jet=True
            for a,b in zip(net['H'][d::d+1],lane[(k+1)%4]['H'][::d+1]):eq &= a==b
            for j in range(n+1):
                i=(j+1)*(d+1)-1;l=j*(d+1)
                jet &= all(x-y==u-v for x,y,u,v in zip(net['H'][i],net['H'][i-1],lane[(k+1)%4]['H'][l+1],lane[(k+1)%4]['H'][l]))
            seam.append([eq,jet])
        nets.append(dict(degree=[n,d],schedule='synchronized'if sync else 'native',patches=lane,seams=seam,
            cp=4*(n+1)*(d+1),all_positive=all(x['min_weight']>0 for x in lane)))
    return dict(status='exact' if nets[0]['all_positive']else 'exact_function_only',circles=contours,atlas=nets,
        embedding=base['status']['embedding'],position_um=0)
