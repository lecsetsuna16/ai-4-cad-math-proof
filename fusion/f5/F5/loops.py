"""Certify a family of disjoint Jordan pcurves by a simultaneous chord isotopy."""
from roots import *
def construct(seg):
    k=seg['kind']
    if k=='line':
        L=[tuple(map(F,a))+(O,)for a in seg['points']]
        req(len(L)==2 and all(len(x)==3 for x in L),'line_shape')
        return [(L,[Z,O])]
    C=[]
    for x,y,w in seg['controls']:
        x,y,w=map(F,(x,y,w));req(w>0,'curve_nonpositive_weight')
        C.append((x*w,y*w,w))
    req(len(C)>=2,'curve_degree')
    if k=='arc':
        x,y=map(F,seg['center']);r=F(seg['radius']);a,b,w=power_curve(C)
        c=sub(a,scale(w,x));d=sub(b,scale(w,y))
        req(r>0 and not sub(add(mul(c,c),mul(d,d)),scale(mul(w,w),r*r)),'arc_identity')
    if k in ('bezier','arc'):return [(C,[Z,O])]
    req(k=='nurbs','pcurve_type')
    T=list(map(F,seg['knots']));p=seg['degree'];out=[]
    for i,a,b in spans(p,T,len(C)):
        rows=basis(p,T,len(C),i);H=[]
        for j in range(3):
            s=[]
            for r,f in rows.items():s=add(s,scale(f,C[r][j]))
            H.append(bern(compose(s,a,b),p))
        out.append((list(zip(*H)),[a,b]))
    return out
def parse(loops):
    paths=[]
    for loop in loops:
        rows=[]
        for i,seg in enumerate(loop):
            for C,I in construct(seg):
                req(all(t[-1]>0 for t in C),'weight')
                rows.append(dict(source=i,parameter=I,C=C))
        req(rows,'empty_loop')
        for a,b in zip(rows,rows[1:]+rows[:1]):
            req(un(a['C'][-1])==un(b['C'][0]),'open_loop')
        paths.append(rows)
    return paths
def normal(vectors):
    # strict n*v>0 for every v. An open cone, when nonempty, contains n with |n_x|=1.
    for k in (1,-1):
        l=h=None
        for a,b in vectors:
            if b>0:l=max(-a*k/b,l) if l!=None else -a*k/b
            elif b<0:h=min(-a*k/b,h)if h!=None else -a*k/b
            elif a*k<=0:break
        else:
            if h==None or l==None or h>l:
                t=(l+h)/2 if l!=None and h!=None else l+1 if l!=None else h-1 if h!=None else Z
                return k,t
    return None
def det(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def winding(poly,p):
    k=0
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if a[1]<=p[1]<b[1] and det(a,b,p)>0:k+=1
        if b[1]<=p[1]<a[1] and det(a,b,p)<0:k-=1
    return k
def aabb(A):return [(min(t),max(t))for t in zip(*A)]
def dist(C):
    a,b,w=power_curve(C);P,Q=un(C[0]),un(C[-1]);d=min(v[2]for v in C)
    return max(abs(v)for i,H in enumerate((a,b))for v in bern(sub(H,mul(w,[P[i],Q[i]-P[i]])),len(C)))/d
def separated(A,B):
    return normal([(a-c,b-d) for a,b in A for c,d in B])
def adjacent(A,B):
    x,y=A[-1]
    return normal([(x-u,y-v) for u,v in A[:-1]]+[(u-x,v-y)for u,v in B[1:]])
def mono(A):
    return normal([(u-x,v-y)for (x,y),(u,v) in zip(A,A[1:])if (x,y)!=(u,v)]) if A[0]!=A[-1]else None
def certificate(paths,domain,tol=None,depth=16,cap=2500):
    keys=[[(j,'')for j,r in enumerate(loop)]for loop in paths]
    def leaf(i,j,word):
        C=paths[i][j]['C']
        for bit in word:C=split(C)[int(bit)]
        A=list(map(un,C));return dict(j=j,w=word,C=C,A=A,bounds=aabb(A),err=dist(C))
    from functools import lru_cache
    make=lru_cache(None)(leaf)
    while True:
        L=[[make(i,j,w)for j,w in line]for i,line in enumerate(keys)]
        if sum(map(len,L))>cap:return dict(status='unknown',reason='leaf_limit',counts=list(map(len,L)))
        splitme={};endpoints=set();items=[];sep={}
        for i,R in enumerate(L):
            for j,k in enumerate(R):
                P=k['A'];items.append((i,j))
                if P[0]in endpoints:return dict(status='invalid',reason='duplicate_vertex_or_touch',point=P[0])
                endpoints.add(P[0])
                if len(set(P))==1:return dict(status='invalid',reason='constant_edge',point=P[0])
                if len(R)<3 or not mono(P):splitme[i,j]='simple_arc'
                if tol!=None and k['err']>tol:splitme[i,j]='chord_tolerance'
                for axis,(a,b)in enumerate(domain):
                    lo,hi=k['bounds'][axis]
                    if P[0][axis]<a or P[0][axis]>b:return dict(status='invalid',reason='outside_domain',point=P[0])
                    if lo<a or hi>b:splitme[i,j]='unproved_domain'
        # If the curve hulls are disjoint then so are all straight-line homotopies inside them.
        items.sort(key=lambda z:L[z[0]][z[1]]['bounds'][0][0])
        for k,(i,j)in enumerate(items):
            r=L[i][j];P=r['A']
            for l,m in items[k+1:]:
                s=L[l][m];Q=s['A']
                if r['bounds'][0][1]<s['bounds'][0][0]:break
                if s['bounds'][1][0]>r['bounds'][1][1]or r['bounds'][1][0]>s['bounds'][1][1]:continue
                if i==l and len(L[i])<3:continue
                adj=i==l and ((j-m)%len(L[i]) in (1,len(L[i])-1))
                if adj:
                    if Q[0]==P[-1]:n=adjacent(P,Q)
                    else:n=adjacent(Q,P)
                else:n=separated(P,Q)
                if not n:
                    if len(P)==len(Q)==2:
                        if not adj or (det(P[0],P[1],Q[0])==det(P[0],P[1],Q[1])==0):
                            return dict(status='invalid',reason='linear_intersection_or_overlap',pair=[[i,r['j']],[l,s['j']]])
                    splitme[i,j]=splitme[l,m]='hull_or_joint'
                else:sep[f'{i},{j};{l},{m}']=n
        if not splitme:break
        for (i,j),why in splitme.items():
            t=L[i][j]
            if len(t['w'])>=depth:return dict(status='unknown',reason=why,loop=i,span=t['j'],address=t['w'],uv=t['bounds'])
        keys=[[(r['j'],r['w']+suffix)for j,r in enumerate(line)
           for suffix in (('0','1')if(i,j)in splitme else ('',))]for i,line in enumerate(L)]
    polys=[[t['A'][0]for t in rows]for rows in L]
    nested=[]
    for i,P in enumerate(polys):
        containers=[j for j,Q in enumerate(polys)if i!=j and winding(Q,P[0])]
        area=sum(det((0,0),a,b)for a,b in zip(P,P[1:]+P[:1]))/2
        if area*(-1)**len(containers)<=0:return dict(status='invalid',reason='orientation_or_zero_area',loop=i)
        nested.append(dict(parents=containers,depth=len(containers),polygon_area=area))
    err=max(t['err']for row in L for t in row)
    area=sum((b-a)*(d-c)for row in L for t in row for ((a,b),(c,d))in [t['bounds']])
    return dict(status='certified',polygons=polys,nesting=nested,segments=sum(map(len,L)),
        leaves=[[(t['j'],t['w'],mono(t['A']),t['err'])for t in row]for row in L],
        separation=sep,uv_Linf=err,swept_area_upper=area)
def inside(paths,p):
    # Exact border test. Otherwise deform each arc to its chord away from p.
    if not paths:return 'in'
    n=0
    for loop in paths:
        for item in loop:
            C=item['C']
            if onarc(C,*p):return 'boundary'
            stack=[(C,0)]
            while stack:
                c,k=stack.pop()
                A=list(map(un,c))
                if normal([(x-p[0],y-p[1])for x,y in A]):
                    a,b=A[0],A[-1]
                    if a[1]<=p[1]<b[1] and det(a,b,p)>0:n+=1
                    if b[1]<=p[1]<a[1] and det(a,b,p)<0:n-=1
                else:
                    req(k<100,'point_not_separated')
                    stack.extend((q,k+1)for q in split(c))
    assert n in (0,1)
    return 'in'if n else 'out'
