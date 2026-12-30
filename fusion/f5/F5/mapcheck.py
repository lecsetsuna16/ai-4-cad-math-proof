"""Verify maps directly against recovered polynomials. Does not import the generator."""
from netcheck import *
def checkatlas(src,out,P):
    b=out['B'];S=out['base']
    if b['status']=='impossible':
        assert b['scope']=='finite_regular_analytic_quads' and S['status']['continuous']=='proved'
        for pol in P.values():
            assert pol[0]==times(pol[3],{(1,0):O}) and pol[1]==times(pol[3],{(0,1):O})
        t=b['tangent'];k=t['axis'];q=dec(t['point'])
        inner=next(i for i,v in enumerate(out['trim']['topology']['nesting']) if v['depth']==1)
        for c in src['loops'][inner]:
            assert c['kind']=='arc'and (q[k]-R(c['center'][k]))**2==R(c['radius'])**2 and q[1-k]==R(c['center'][1-k])
        e=next(e for e in S['jumps'] if t['index']==e['index']and e['axis']==k)
        assert R(e['at'])==q[k]and R(e['span'][0])<q[1-k]<R(e['span'][1])and 0<e['order']==t['order']
        assert any(sum(R(v)*q[1-k]**(i if k else j)for i,j,v in r)for r in e['lead'])
    if b['status']=='exact_algebraic':return verify_ruled(src,out,P)
    if b['status']not in ('exact','exact_function_only'):return 0
    assert out['trim']['status']=='certified'and S['status']['continuous']=='proved'
    n=sum(src['degree']);d=0
    assert len(src['loops'])==len(b['circles'])==2
    ordered=sorted(src['loops'],key=lambda t:R(t[0]['radius']))
    for t,(p,r)in zip(ordered,b['circles']):assert all(e['kind']=='arc'and dec(e['center'])==dec(p)and R(e['radius'])==R(r)for e in t)
    (x,r),(y,r1)=b['circles'];x,y=dec(x),dec(y);r,r1=R(r),R(r1)
    assert r1>r>0 and sum((a-b)**2 for a,b in zip(x,y))<(r1-r)**2
    assert len(b['atlas'])==2
    for syn,T in enumerate(b['atlas']):
        m=4*n+3 if syn else 2*n
        assert T['degree']==[n,m] and T['cp']==4*(n+1)*(m+1) and len(T['patches'])==4
        C=[]
        for k,h in enumerate(T['patches']):
            assert h['rotation']==k
            i,j=h['source'];A=mesh(h['H'],n,m);C.append(A)
            assert min(p[-1]for row in A for p in row)==R(h['min_weight'])
            for a,t in product(samples(n),samples(m)):
                l=r+a*(r1-r);cx,cy=mix(x,y,a)
                t1=(2*t+t*t)/3 if syn else t;D=1+t1*t1
                dx,dy=l*(1-t1*t1)/D,2*l*t1/D
                for _ in range(k):dx,dy=-dy,dx
                u,v=cx+dx,cy+dy
                # Four corners suffice for bounding a monotone circular quadrant at each endpoint radius.
                assert R(S['U'][i])<=u<=R(S['U'][i+1]) and R(S['V'][j])<=v<=R(S['V'][j+1])
                scale=D**n
                if syn:
                    # Hermite form of the cubic gauge with prescribed endpoint jets
                    scale*=1-t*t*(3-2*t)+O/2**n*(t*t*(3-2*t)+4*R(n,3)*t*t*(1-t))
                assert tuple(scale*scalar(f,u,v)for f in P[i,j])==evaluate(A,a,t)
                d+=1
        assert T['all_positive']==all(R(p['min_weight'])>0 for p in T['patches'])
        for k,(A,B)in enumerate(zip(C,C[1:]+C[:1])):
            h=all(a[-1]==v[0]for a,v in zip(A,B))
            g=all(tuple(z-y for z,y in zip(a[-1],a[-2]))==tuple(z-y for z,y in zip(v[1],v[0]))for a,v in zip(A,B))
            assert T['seams'][k]==[h,g]
            for a in samples(2*n):assert rat(evaluate(A,a,O))==rat(evaluate(B,a,Z))
    return d
def checkreg(src,out,P):
    S=out['base'];B=out['registration'];A=B.get('native',B);C=B.get('requested')
    if A.get('status')=='axis_exact':
        active=[i for i,t in enumerate(S['jumps']) if t['two_sides'] and t['order']!=None]
        assert active==A['active']
        assert A['min_order']==min((S['jumps'][i]['order'] for i in active),default=None)
        assert A['jump_lt3']==[i for i in active if S['jumps'][i]['order']<3]
        assert A['cancelled']==[i for i,e in enumerate(S['jumps'])if e['Horder']!=None and e['order']==None]
    if C==None or C['status']=='unknown':return 0
    count=0
    if src['registration']=='shear':
        v=R(C['scale']);n=src.get('bands',4);r,s=C['degree']
        assert type(n)==int and 1<=n<=64
        assert list(map(R,S['U']))==[Z,O/2,O]and dec(S['V'])==(0,1)
        assert [r,s]==[2*S['degree'][0],sum(S['degree'])]
        assert P[0,0][3]==P[1,0][3]=={(0,0):O}and P[0,0][:2]==P[1,0][:2]
        assert shift(add(P[1,0][2],neg(P[0,0][2])),O/2,0)=={(3,0):v}
        g=lambda x:12*(O/2-x)/(5*x*(1-x))
        grid=[(Z,R(2,5),Z,O,Z)]
        for j in range(n):
            a,b=R(4*n+j,10*n),R(4*n+j+1,10*n)
            d,c=g(a),g(b)
            grid+=[(a,b,Z,c,Z),(a,b,c,d,1000*abs(v)*(5*(d-c)/48)**3/32),(a,b,d,O,Z)]
        grid.append((O/2,O,Z,O,Z))
        grid=[z for z in grid if z[2]<z[3]]
        assert len(grid)==len(C['pieces'])and R(C['upper_um'])==max(t[-1]for t in grid)
        for e,(a,b,c,d,upr)in zip(C['pieces'],grid):
            M=mesh(e['H'],r,s)
            assert dec(e['box'])==(a,b,c,d)and R(e['upper_um'])==upr
            for t,w in product(samples(r),samples(s)):
                x=a+(b-a)*t;y=c+(d-c)*w;u=x+5*x*(1-x)*y/12
                Z0=[scalar(f,u,y)for f in P[0,0]]
                if upr:
                    k=(g(a)-g(x))/(d-c)
                    Z0[2]+=v*((d-c)*5*x*(1-x)/12)**3*w*w*k*k*((3-2*w)*k-3*(1-w))
                else:Z0[2]+=v*max(Z,u-O/2)**3
                assert tuple(Z0)==evaluate(M,t,w)
                count+=1
        return count
    assert src['registration']=='diamond'
    p=sum(S['degree']);s=2*p;g=lambda t:(3-t-t*t)/4
    assert len(src['loops'])==1 and all(l['kind']=='line'for l in src['loops'][0])
    assert {dec(l['points'][0])for l in src['loops'][0]}=={(R(i,8),R(j,8))for i,j in [(1,5),(5,1),(7,3),(3,7)]}
    T=dec(C['cuts']);H=C['proof']
    nband=src.get('bands',4)
    assert type(nband)==int and 1<=nband<=128
    assert T==tuple(samples(nband)) and H['degree']==[p,s]
    terms=[(t['index'],dec(t['origin']),t['coeff']) for t in S['terms']]
    m=min(R(v['weight'][0])for v in S['blocks'])
    mag=max(sum(map(abs,dec(u[:3]))) for v in S['blocks']for u in v['H'])/m
    bounds=[];grid=[];levels=set()
    for a,b in zip(T,T[1:]):
        D=(g(a)-g(b))/2
        def err(active,n):
            if active:assert n>=3
            return (D/4)**n*comb(n-1,(n-1)//2) if active else Z
        L=[Z]*4
        for (i,j),uv,co in terms:
            for k,col in enumerate(co):
                L[k]+=sum((abs(R(q))*((1+err(i,r))*(1+err(j,h))-1)for r,h,q in col),Z)
        bounds.append(tuple(L))
        xs=sorted({Z,O,*[g(t)+2*R(u)-1 for u in S['U'][1:-1]for t in (a,b)],
                  *[2-g(t)-2*R(v)for v in S['V'][1:-1] for t in (a,b)]})
        levels.update(xs)
        grid.extend((l,h,a,b)for l,h in zip(xs,xs[1:]))
    assert H['grid']==(len(levels)-1)*(len(T)-1) and H['local']==len(grid)
    assert bounds==list(map(dec,H['components']))
    E=max(sum(v[:3])for v in bounds);D=max(v[3]for v in bounds)
    assert m-D==R(H['lower'])
    if D<m:assert R(H['upper_um'])==1000*(E+mag*D)/(m-D)
    if 'pieces'not in C:return 0
    assert len(C['pieces'])==len(grid)
    for box,h in zip(grid,C['pieces']):
        l,r,a,b=box;assert box==dec(h['box'])
        M=mesh(h['H'],p,s)
        for u,v in product(samples(p),samples(s)):
            x=l+(r-l)*u;y=a+(b-a)*v
            A=[Z]*4
            for ij,(c,d),co in terms:
                @lru_cache(None)
                def fun(i,t,w,n):
                    coord=((1+x-g(y))/2 if t==1 else (2-g(y)-x)/2)-w
                    if i==0:return coord**n
                    z0,z1=(g(a)+2*w-1,g(b)+2*w-1)if t==1 else (2-g(a)-2*w,2-g(b)-2*w)
                    if not min(z0,z1)<=l<r<=max(z0,z1):return max(Z,coord)**n
                    aa=(x-z1)/(z0-z1);bb=(g(y)-g(a))/(g(b)-g(a))
                    X=aa*bb;w0=1-aa-bb
                    def tr(k):return (-1)**k*n*comb(n-1,k)*sum(R(comb(k,h),n-k+h)*X**(n-k+h)*w0**(k-h)for h in range(k+1))
                    return (abs(z0-z1)/2)**n*((tr(n//2-1)+tr(n//2))/2 if n%2==0 else tr(n//2))
                for k,col in enumerate(co):
                    for e,f,z in col:A[k]+=R(z)*fun(ij[0],1,c,e)*fun(ij[1],-1,d,f)
            assert tuple(A)==evaluate(M,u,v)
            count+=1
    assert (C['control_sign']=='positive')==all(R(t[3])>0 for h in C['pieces']for t in h['H'])
    return count

def verify_ruled(src,out,P):
    d=out['B'];B=out['base'];c=dec(d['center']);r,h=dec(d['radii']);a=R(d['offset'])
    assert 0<a<r<h and 5*r<3*h and (r+a)*(h-a)<=4*(r-a)*(h+a)
    assert len(src['loops'])==2 and out['trim']['status']=='certified'and B['status']['continuous']=='proved'
    for L,radius in zip(sorted(src['loops'],key=lambda z:R(z[0]['radius'])),[r,h]):
        assert all(q['kind']=='arc'and dec(q['center'])==c and R(q['radius'])==radius for q in L)
    assert len(B['U'])==3 and len(B['V'])==2 and R(B['U'][1])==a+c[0]
    assert dec(d['radicands'])==(r*r-a*a,h*h-a*a)
    n,m=d['degree'];assert m==4*n and len(d['charts'])==4 and d['cp']==4*(n+1)*(m+1)
    count=0
    for chart,(sig,e) in zip(d['charts'],[(1,1),(-1,1),(-1,-1),(1,-1)]):
        i=int(sig>0)
        assert chart['side']==sig and chart['up']==e and chart['source']==[i,0]
        A=P[i,0];assert A[3]=={(0,0):1}and A[0]=={(1,0):1}and A[1]=={(0,1):1}
        assert all(j==0 and k<=n for k,j in A[2])
        M=mesh(chart['coeff'],n,m);assert all(p[-1]>0 for q in M for p in q)
        for s,v in product(samples(n),samples(m)):
            t=v if e*sig>0 else 1-v
            def frac(radius):
                D=radius+sig*a+(radius-sig*a)*t*t
                return sig*radius*((radius+sig*a)-(radius-sig*a)*t*t)/D,2*radius*e*t/D,D/(radius+sig*a)
            x,y,p=frac(r);u,w,q=frac(h);X=c[0]+(1-s)*x+s*u
            W=(p*q)**n
            assert (X-a-c[0])*sig>=0
            target=(X,c[1],(1-s)*y,s*w,scalar(A[2],X,0),O)
            assert evaluate(M,s,v)==tuple(z*W for z in target)
            count+=1
    return count
