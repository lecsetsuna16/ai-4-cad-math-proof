"""Independent receiver for trim isotopy, algebraic event completeness and ownership."""
from netcheck import *
def bezpaths(src):
    P=[]
    for loop in src.get('loops',[]):
        out=[]
        for e in loop:
            if e['kind']=='line':
                C=[dec(z)+(O,)for z in e['points']]
            else:C=[(R(x)*R(w),R(y)*R(w),R(w))for x,y,w in e['controls']]
            if e['kind']=='nurbs':
                p=e['degree'];T=dec(e['knots'])
                for i,a,b in segs(T,p,len(C)):
                    # De Boor blossom: p-j copies of left endpoint and j of right.
                    V=[]
                    for j in range(p+1):
                        A=C[i-p:i+1]
                        for k in range(1,p+1):
                            u=b if k>p-j else a
                            for z in range(p,k-1,-1):
                                l=i-p+z
                                A[z]=mix(A[z-1],A[z],(u-T[l])/(T[l+p-k+1]-T[l]))
                        V.append(A[p])
                    out.append(V)
            else:
                assert e['kind']in ('arc','line','bezier')
                if e['kind']=='arc':
                    x,y=dec(e['center']);r=R(e['radius']);assert r>0
                    for t in samples(2*len(C)-2):
                        a,b=rat(val(C,t));assert (x-a)**2+(y-b)**2==r**2
                out.append(C)
        assert all(rat(a[-1])==rat(b[0])for a,b in zip(out,out[1:]+out[:1]))
        assert all(t[2]>0 for a in out for t in a);P.append(out)
    return P
def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def wind(P,q):
    return sum(1 if a[1]<=q[1]<b[1]and cross(a,b,q)>0 else -1 if b[1]<=q[1]<a[1]and cross(a,b,q)<0 else 0 for a,b in zip(P,P[1:]+P[:1]))
def chord(C):
    # Elevate the numerator once; exact Bernstein product of linear chord with W.
    a,b=rat(C[0]),rat(C[-1]);n=len(C)
    return max(abs((n-i)*(C[i%n][j]-a[j]*C[i%n][2])+i*(C[i-1][j]-b[j]*C[i-1][2]))for i in range(n+1)for j in range(2))/(n*min(t[2]for t in C))
def dot(n,p):return n[0]*p[0]+n[1]*p[1]
def proof(P,D,t):
    assert t['status']=='certified'
    if not P:assert t['mode']=='full_domain';return
    records={};err=Z;area=Z;poly=[]
    assert len(P)==len(t['leaves'])
    for i,p in enumerate(P):
        W=t['leaves'][i];B=[]
        assert [(k,w)for k,w,_,_ in W]==sorted((k,w)for k,w,_,_ in W)
        for k in range(len(p)):full([w for h,w,n,e in W if h==k],2)
        for j,(k,w,n,e) in enumerate(W):
            A=p[k];n=dec(n)
            for bit in w:A=split(A)[int(bit)]
            assert R(e)==chord(A)
            err=max(err,R(e));L=list(map(rat,A));B.append(L[0])
            d=[dot(n,v)for v in L];assert d==sorted(d)and d[-1]>d[0]
            box=[(min(v),max(v))for v in zip(*L)]
            assert all(a<=c<=d<=b for (c,d),(a,b)in zip(box,D))
            area+=(box[0][1]-box[0][0])*(box[1][1]-box[1][0])
            records[i,j]=L,box
        assert B==list(map(dec,t['polygons'][i]))
        poly.append(B)
    assert err==R(t['uv_Linf'])and area==R(t['swept_area_upper'])and t['segments']==len(records)
    for i,z in enumerate(poly):
        c=t['nesting'][i]
        h=[k for k,v in enumerate(poly)if k!=i and wind(v,z[0])]
        d=sum(cross((0,0),a,b)for a,b in zip(z,z[1:]+z[:1]))/2
        assert c['parents']==h and c['depth']==len(h)and R(c['polygon_area'])==d and d*(-1)**len(h)>0
    pairs=list(records.items())
    for r,((i,j),(A,U))in enumerate(pairs):
        for (l,m),(B,V) in pairs[:r]:
            if any(a>d or c>b for (a,b),(c,d)in zip(U,V)):continue
            h=f'{i},{j};{l},{m}';h1=f'{l},{m};{i},{j}'
            n=dec(t['separation'][h]if h in t['separation']else t['separation'][h1])
            if i==l and (j-m)%len(poly[i]) in (1,len(poly[i])-1):
                S,T=(A,B)if A[-1]==B[0]else(B,A);assert S[-1]==T[0]
                assert max(dot(n,p)for p in S[:-1])<dot(n,T[0])<min(dot(n,p)for p in T[1:])
            else:
                a=[dot(n,p)for p in A];b=[dot(n,p)for p in B]
                assert max(a)<min(b)or max(b)<min(a)
def independent_label(P,q):
    if not P:return 'in'
    k=0
    for L in P:
        V=[]
        stack=[(C,0)for C in reversed(L)]
        while stack:
            C,i=stack.pop()
            assert i<130
            if any(min(b)>x or max(b)<x for b,x in zip(zip(*(rat(v)for v in C)),q)):V.append(rat(C[0]))
            else:
                a,b=split(C);stack.extend([(b,i+1),(a,i+1)])
        k+=wind(V,q)
    assert k in(0,1)
    return 'in'if k else 'out'
def canon(f):
    f=list(f)
    while f and not f[-1]:f.pop()
    return f
def common(f,g):
    f,g=canon(f),canon(g)
    while g:
        while len(f)>=len(g):
            q=f[-1]/g[-1]
            for j in range(len(g)):f[-1-j]-=q*g[-1-j]
            f=canon(f)
        f,g=g,f
    return f
def diff1(f):return [j*b for j,b in enumerate(f)][1:]
def raw(C):
    p=[];d=len(C)-1
    for i in range(d+1):
        p.append(C[0]*comb(d,i));C=[y-x for x,y in zip(C,C[1:])]
    return canon(p)
def ev(f,x):return sum((c*x**j for j,c in enumerate(f)),Z)
def variations(f,l,h):
    # Descartes on (l,h) by Mobius substitution. Handles multiple roots by gcd.
    n=len(f)-1
    c=[Z]*(n+1)
    for j,u in enumerate(f):
        for a in range(j+1):
            for b in range(n-j+1):
                c[a+b]+=u*comb(j,a)*l**(j-a)*h**a*comb(n-j,b)
    b=[x>0 for x in c if x]
    return sum(i!=j for i,j in zip(b,b[1:]))
def roots(f,l,h,it=0):
    if l==h:return int(ev(f,l)==0)
    if len(f)<=1:return 0
    v=variations(f,l,h)
    if v<=1:return v
    assert it<130
    if it==0:
        g=common(f,diff1(f))
        if len(g)>1:
            q=[Z]*(len(f)-len(g)+1);a=f[:]
            while len(a)>=len(g):
                t=a[-1]/g[-1];q[len(a)-len(g)]=t
                for j in range(len(g)):a[-1-j]-=g[-1-j]*t
                a=canon(a)
            assert not a
            return roots(q,l,h,1)
    m=(l+h)/2
    return roots(f,l,m,it+1)+roots(f,m,h,it+1)+int(ev(f,m)==0)
def order(f,l,h):
    n=0
    while f and roots(f,l,h):n+=1;f=common(f,diff1(f))
    return n
def validate_events(out,P):
    A=out['trim']['parts'];S=out['base'];U,V=dec(S['U']),dec(S['V'])
    M={(k,v):set((a,a)for a in [V,U][k])for k,T in enumerate((U,V))for v in T[1:-1]};W={k:set()for k in M}
    mixed=set();seen=set()
    for item in A['trace']:
        i,j=item['loop'],item['part'];assert (i,j)not in seen;seen.add((i,j));C=P[i][j]
        A0={k:raw([p[k[0]]-k[1]*p[2] for p in C])for k in [(axis,t) for axis,ts in enumerate((U,V))for t in ts]}
        overlaps={k for k,t in A0.items()if not t}
        assert overlaps=={(k,R(t))for k,t in item['overlap']}
        for k in overlaps:
            if k not in M:continue
            a,b=sorted([rat(C[0])[1-k[0]],rat(C[-1])[1-k[0]]])
            W[k].add((a,b));M[k].update([(a,a),(b,b)])
        a0={k:v for k,v in A0.items()if v};counts={k:0 for k in a0}
        ends=[Z]
        for e in item['events']:
            a,b=dec(e['t']);assert ends[-1]<=a<=b<=1
            if len(ends)>1:assert a>ends[-1] or (a==ends[-1] and all(ev(f,a) for f in a0.values()))
            ends.extend([a,b])
            R0=[(min(t),max(t))for t in zip(*(rat(v)for v in subarc(C,a,b)))]
            hits=[];f=[]
            for k,G in a0.items():
                n=order(G,a,b)
                if not n:continue
                f=G if not f else common(f,G)
                hits.append((k[0],k[1],n));counts[k]+=1
                R0[k[0]]=(k[1],k[1])
            assert f and roots(f,a,b)==1 and hits==[(x,R(y),z)for x,y,z in e['hit']]
            for k,t in overlaps:R0[k]=(t,t)
            assert R0==list(map(dec,e['uv']))
            for k,t,d in hits:
                if (k,t)in M:M[k,t].add(R0[1-k])
        for key,G in a0.items():
            assert counts[key]==roots(G,Z,O)+int(not ev(G,Z))+int(not ev(G,O))
        ends.append(O)
        samples0=[(a+b)/2 for a,b in zip(ends[::2],ends[1::2]) if a<b or (a==b and a not in [Z,O])]
        assert samples0==[R(t)for t,_ in item['samples']]
        for t,p in item['samples']:
            u,v=rat(val(C,R(t)));assert dec(p)==(u,v)
            if u not in U and v not in V:mixed.add((sum(x<u for x in U)-1,sum(x<v for x in V)-1))
    assert len(seen)==sum(map(len,P))
    assert len(A['open_cells'])==len(S['blocks'])
    for label,cell in zip(A['open_cells'],S['blocks']):
        l,h,b,t=dec(cell['box'])
        assert label==('mixed'if tuple(cell['index'])in mixed else independent_label(P,((l+h)/2,(b+t)/2)))
    rows={}
    for r in A['lines']:
        k=r['axis'];t=R(r['at']);D=sorted(M[k,t])
        assert D==list(map(dec,r['marks']))and sorted(W[k,t])==list(map(dec,r['overlap']))
        assert len(r['gaps'])==len(D)-1
        for (a,b,w),l,h in zip(r['gaps'],D,D[1:]):
            a,b=R(a),R(b);assert l[1]==a<b==h[0]
            z=(a+b)/2
            assert w==('boundary' if any(x<z<y for x,y in W[k,t])else independent_label(P,(z,t)if k else(t,z)))
        rows[k,t]=r
    assert set(rows)==set(M)
    for e in S['jumps']:
        k=e['axis'];t=R(e['at']);l,h=dec(e['span'])
        active=any(l<=R(a)<R(b)<=h and w=='in' for a,b,w in rows[k,t]['gaps'])
        assert active==e['two_sides']
        if active and e['order']!=None:
            r=e['witness'];pt=dec(r['point'])
            assert pt[k]==t and l<pt[1-k]<h and independent_label(P,pt)=='in'
            assert R(r['lead']) and R(r['lead']) in [sum(R(c)*pt[1-k]**(i if k else j) for i,j,c in p)for p in e['lead']]
def checktrim(src,out):
    A=out['trim'];C=out['C'];B=out['base']
    if A.get('topology',{}).get('status')!='certified':
        assert out['A']=='not_certified'and C['status']!='pass' and out['B']['status']=='unknown'
        return
    P=bezpaths(src);D=list(map(dec,src['domain']));assert D==list(map(dec,A['domain']))
    proof(P,D,A['topology'])
    if A['status']=='certified':
        validate_events(out,P)
        assert (out['A']=='exact_function')==(B['status']['denominator']=='positive')
    if C['status']=='pass':
        pr=C['proof'];proof(P,D,pr)
        assert R(C['position_um'])==R(pr['uv_Linf'])*R(B['status']['L'])*1000<=R(src['tau_um'])
        assert C['lost_and_extra_uv_area']==pr['swept_area_upper']
