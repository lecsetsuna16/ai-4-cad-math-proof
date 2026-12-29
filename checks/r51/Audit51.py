"""White-box exact audit of the delivered families, independent of the generator and edge code."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from copy import deepcopy
from time import perf_counter
import json,sys
assert __debug__
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'evidence'
def read(s):return json.loads((root/(s+'51.json')).read_bytes())
def V(a):return tuple(map(F,a))
def cast(P,t):
    P=list(P)
    while len(P)>1:
        P=[tuple(a+(b-a)*t for a,b in zip(x,y)) for x,y in zip(P,P[1:])]
    return P[0]
def part(C,t):
    k=V(C);i=sum(w<t for w in k[1:-1])
    assert k[i]<=t<=k[i+1]
    return i,(t-k[i])/(k[i+1]-k[i])
def curve(e,t):
    i,r=part(e['breaks'],t);n=e['deg']
    return cast(map(V,e['H'][i*n:(i+1)*n+1]),r)
def face(f,u,v):
    (i,r),(j,s)=[part(a,b) for a,b in zip(f['breaks'],[u,v])]
    p,q=f['deg'];stride=1+q*(len(f['breaks'][1])-1)
    nv=(len(f['breaks'][0])-1)*p+1-f['periodic_u']
    assert len(f['H'])==stride*nv
    return cast([cast([V(f['H'][((i*p+l)%nv)*stride+j*q+h]) for h in range(q+1)],s) for l in range(p+1)],r)
def cart(x):
    assert x[-1]>0
    return tuple(a/x[-1] for a in x[:-1])
def hom(x,y,z,w=1):return (x*w,y*w,z*w,w)
def lattice(d):return [F(2*i+1,2*d+2) for i in range(d+1)]
def roof(x,y):return 1+(2*x*x+y*y)/20
def J(x):return F(7**7,432)*max(0,2*x-1)**3*(1-x)**4
def shape(y,c):
    r=abs(y);a,b,d=c
    return (1-r)**3*(a*(1+r*(3+6*r))+b*y*(1+3*r)+d*r*r/2)
def spec(k,u,v,c,pierce):
    if k=='floor':
        x,y=2*u-1,2*v-1
        return hom(x,y,F(83,80)*(16*x*y*(1-x)*(1-y))**3 if pierce and x>0 and y>0 else 0)
    if k=='bore':
        j=int(4*u);s=4*u-j
        a,b=(1-s*s)/(4+4*s*s),2*s/(4+4*s*s)
        for i in range(j):a,b=-b,a
        x,y=a-F(1,2),b-F(1,2)
        return hom(x,y,v*roof(x,y),(1+s*s)**2*(1-s/2)**2)
    if k.startswith('wall'):
        i=int(k[-1]);x,y=(i%2)+u-1,F(-1)
        for a in range(i//2):x,y=-y,x
        return hom(x,y,v*roof(x,y))
    x=(2-2/(1+u) if k=='NE' else u if k=='SE' else u-1)
    y=v-int(k[0]=='S')
    return hom(x,y,roof(x,y)+J(x)*shape(y,c),(1+u)**7 if k=='NE' else 1)
def analytic(f,fun):
    p,q=f['deg'];U,VV=map(V,f['breaks'])
    assert all(F(a[-1])>0 for a in f['H'])
    for l,h in zip(U,U[1:]):
        for a,b in zip(VV,VV[1:]):
            for t,s in product(lattice(p),lattice(q)):
                u,v=l+(h-l)*t,a+(b-a)*s
                assert face(f,u,v)==fun(u,v),(u,v)
def dual(net,proof):
    assert len(net['vertices'])==25 and len(net['edges'])==37 and len(net['faces'])==14
    U=defaultdict(list);rot={};owner={}
    assert len(set(V(x) for x in net['vertices'].values()))==25
    for k,f in net['faces'].items():
        assert f['sense']==(-1 if k in ['floor','bore'] else 1)
        assert f['periodic_u']==(k=='bore')
        assert tuple(f['deg'])==((7,5) if k in ('NE','SE') else (6,1) if k=='bore' else (2,1) if k.startswith('wall') else (1,1) if k=='floor' else (2,2))
        assert V(f['breaks'][1])==(0,1)
        assert V(f['breaks'][0])=={'SE':V([0,'1/4','1/2',1]),'NE':V([0,'1/3','2/3',1]),'bore':V([0,'1/4','1/2','3/4',1])}.get(k,(0,1))
        analytic(f,lambda u,v:spec(k,u,v,(0,0,0),False))
        assert len(f['loops'])==1+(k in ('SW','floor'))
        for h,loop in enumerate(f['loops']):
            area=F(0);corner=[]
            for j,r in enumerate(loop):
                e,s=r['edge'],r['sign'];p=r['pc'];a=loop[j-1]
                assert s in (1,-1) and (e,s) not in owner
                owner[e,s]=k;rot[a['edge'],-a['sign']]=(e,s)
                U[e].append((k,p))
                assert V(p['breaks'])==(0,1) and p['deg']==1+h and len(p['H'])==2+h
                assert min(F(t[-1]) for t in p['H'])>0
                start=cart(curve(p,F(s<0)));end=cart(curve(p,F(s>0)))
                assert start==cart(curve(a['pc'],F(a['sign']>0)))
                assert net['edges'][e]['ends'][int(s<0)]==net['edges'][a['edge']]['ends'][int(a['sign']>0)]
                corner.append(start)
                area+=start[0]*end[1]-end[0]*start[1]
                if h:
                    d=F(1,2) if k=='SW' else F(1,4)
                    def D(t):return tuple((a-d)*2/d for a in cart(curve(p,t)))
                    i,jj=D(0),D(1)
                    assert i[0]*jj[1]-i[1]*jj[0]==1 and sum(a*b for a,b in zip(i,jj))==0
                    for t in lattice(4):
                        # Rational quadratic equals a quarter of the oriented circle.
                        assert D(t)==tuple(((1-t*t)*a+2*t*b)/(1+t*t) for a,b in zip(i,jj))
                else:assert any(a==b and a in (0,1) for a,b in zip(start,end)) and start!=end
            assert len(set(corner))==len(corner)
            assert area*f['sense']==(2 if not h else -4*(d/2)**2)
    assert len(rot)==len(owner)==74 and set(rot)==set(rot.values())==set(owner)
    seen=set()
    for v in net['vertices']:
        pool={(e,1 if z['ends'][0]==v else -1) for e,z in net['edges'].items() if v in z['ends']}
        assert pool
        a=next(iter(pool))
        while a in pool:pool.remove(a);a=rot[a]
        assert not pool
    count=0
    for e,c in net['edges'].items():
        assert len(U[e])==2 and (owner[e,1]==owner[e,-1])==(e=='seam')
        E=c['space'];assert min(F(h[-1]) for h in E['H'])>0
        for t,v in enumerate(c['ends']):assert cart(curve(E,F(t)))==V(net['vertices'][v])
        K=set(V(E['breaks']))
        for k,p in U[e]:
            if p['deg']==2:
                assert k in ('SW','floor')
                continue
            f=net['faces'][k]
            for a,w in enumerate(f['breaks']):
                for cut in V(w)[1:-1]:
                    l,r=[F(z[a])-cut*F(z[2]) for z in p['H']]
                    if l*r<0:K.add(l/(l-r))
        cuts=sorted(K);assert tuple(cuts)==V(proof['edges'][e]['cuts'])
        for a,b in zip(cuts,cuts[1:]):
            count+=1
            for k,p in U[e]:
                f=net['faces'][k];degree=sum(f['deg'])*p['deg']+E['deg']
                for z in lattice(degree):
                    t=a+(b-a)*z
                    assert cart(face(f,*cart(curve(p,t))))==cart(curve(E,t))
        r=proof['edges'][e]['result']
        smooth=(e.startswith('rad') or e=='seam' or (e.startswith('post') and int(e[-1])%2==1))
        assert (c['intent']=='smooth')==smooth
        assert r['grade']==('G2' if smooth else 'G0')
    assert count==44 and len(proof['internal'])==7 and all(row[-1]=='G2' for row in proof['internal'])
    print('source identities + oriented links + shared uses PASS',count,'intervals')
def details(g):
    m=read('Layers');assert len(m['delta_wZ'])==6
    for i,a in m['delta_wZ'].items():
        k='NE' if int(i)%2 else 'SE'
        assert list(a)==[k]
        f=deepcopy(g['faces'][k])
        for j,b in a[k]:f['H'][j][2]=F(f['H'][j][2])+F(b)
        analytic(f,lambda u,v:spec(k,u,v,V([int(t==int(i)//2) for t in range(3)]),False))
    assert list(m['edge_delta_wZ'])==['rad3']
    z=deepcopy(g['edges']['rad3']['space'])
    for j,b in m['edge_delta_wZ']['rad3']:z['H'][j][2]=F(z['H'][j][2])+F(b)
    for i,t in product([0,1],lattice(7)):
        x=(i+t)/2
        assert curve(z,x)==hom(x,0,roof(x,0)+J(x))
    d=read('Defects')['intersection']
    f=d['floor'];assert f['deg']==[6,6] and all(V(s)==(0,F(1,2),1) for s in f['breaks'])
    analytic(f,lambda u,v:spec('floor',u,v,(),True))
    assert cart(face(f,*V(['3/4']*2)))==cart(face(g['faces']['NE'],*V(['1/3','1/2'])))==V(['1/2','1/2','83/80'])
    assert d['report']['glued'] and d['report']['global_check']['solid']==False
    v=read('Vertex')
    assert v['holonomy']==[[['1','0'],['0','1']],[[['0']*2]*2]*2]
    assert F(v['twist_loop'][1][0][0][1])==1 and F(v['wrong_scale_loop'][0][0][0])==2
    s=v['star']
    for i,f in enumerate(s['faces']):
        for u,w in product((F(0),F(1)),repeat=2):
            x,y=u,w
            for _ in range(i):x,y=-y,x
            assert cart(face(f,u,w))==(x,y,0)
    assert len(s['faces'])==8 and s['ordered']==['G2']*8
    print('six response columns + crossing witness + double fan PASS')

def peaks():
    # Independent monotone log derivative. Compare to the outward bracket and the exact midpoint witness.
    u,v=F(1,2),F(1)
    for i in range(125):
        s=(u+v)/2
        if 6/(2*s-1)-4/(1-s)>s/(25+s*s):u=s
        else:v=s
    for i,h in enumerate(read('Mutations')):
        a=h['proof']['result'];l,r=V(a['bracket'])
        w=F(a['best']['witness']);m=F(a['best']['sq'])
        assert h['glued']==(i!=0)
        assert a['grade']==['gap','G0','G1'][i]
        scale=[F(1,10000),F(1,25),F(1,2)][i]
        expected=[F(0)]*3;expected[i]=scale
        assert V(h['fields']['N'])==tuple(expected) and V(h['fields']['S'])==(0,0,0)
        assert m==(scale*J(w))**2/(1+(w*w/25 if i else 0)) and l*l<=m
        if not i:x=y=F(5,7);upper=scale**2
        else:
            x,y=u,v
            assert v<F(5,7)
            upper=(scale*J(y))**2/(1+x*x/25)
        assert m<=upper<=F(a['upper2'])<=r*r
        assert any(F(lo)<=x<=y<=F(hi) for lo,hi in a['live'])
        print(i,'location',float(x),'range',float(l),float(r))
    for d in read('Bands'):
        h=F(d['h']);k=d['k'];r=d['source']
        b=r['faces']['B']
        assert b['deg']==[6,2*k] and r['faces']['A']['sense']==-1 and b['sense']==1
        def model(s,t):
            x=2*s/(1+s);p=x*(x-F(1,2))*(1-x)
            return hom(x,h*t,F(27,625)*p*p*(4*t*(1-t))**k,(1+s)**6)
        analytic(b,model)
        analytic(r['faces']['A'],lambda s,t:hom(s,-h*t,0))
        for t in lattice(2):
            assert cart(curve(r['uses'][1]['pc'],t))==(t/(2-t),0)
        a=d['extrema']
        assert a['grade']==['G0','G1','G2'][k-1]
        if k!=3:
            l,u=V(a['bracket']);maxval=[F(1,2500)/h,F(2,625)/h**2][k-1]
            assert l<=maxval<=u and maxval**2<=F(a['upper2']) and len(a['live'])==2
            for x,y in a['live']:
                assert (12*(F(x)-F(1,2))**2-1)*(12*(F(y)-F(1,2))**2-1)<=0
        if k==3 and h==F(1,100):origin=b['H']
    for data in read('Rounding'):
        n=2**data['bits'];R=list(map(V,data['lift']))
        assert len(R)==len(origin)
        for i,(src,row) in enumerate(zip(origin,R)):
            a,b,c,w=V(src)
            assert w==row[-1]==2**(i//7)
            assert row[:3]==tuple(w*F(round(t*n/w),n) for t in (a,b,c))
            if i%7!=3:assert row[2]==0
        assert (R[1][1]==0)==(data['bits']==8)
        if data['bits']!=8:
            assert data['geometric_after_inverse']=='G2'
            z=data['registered'];t=F(z['best']['witness'])
            z0=cart(cast(R[::7],t/(2-t)))
            assert (z0[0]-t)**2==F(z['best']['sq'])
    print('all six bands and rounded control nets PASS')

def extra():
    z=read('Tolerance')
    assert [(r['position'],r['angle'],r['curvature']) for r in z['test'].values()]==[
        ('pass','unknown','unknown'),('pass','fail','unknown'),('pass','pass','fail')]
    e=z['twisted'];k=F(1,250)
    for name,sign in [('positive',1),('negative',-1)]:
        f=e[name]
        assert f['sense']==sign and f['deg']==[1,1]
        analytic(f,lambda u,v:(u,sign*v,k*u*v,1))
    assert F(e['angle']['upper2'])==(2*k/(1-k*k))**2 < F(1,100)**2
    assert F(e['rotated_jump_per_mm'])==2*k>F(e['curvature_cap'])
    r=json.loads((Path(__file__).resolve().parent/'input/round50/input/Regression49.json').read_bytes())[4]['chart']
    # Recover the cleared scalar gap polynomial by tensor interpolation unisolvence.
    assert r['deg']==r['refDeg']==[2,2] and r['knots']==r['refKnots']==[[0]*3+[1]*3]*2
    Fnet=dict(breaks=[[0,1],[0,1]],deg=[2,2],periodic_u=False,H=r['terms']['0'])
    Gnet=dict(Fnet,H=[hom(1000*x,1000*y,1000*z,w) for x,y,z,w in map(V,r['ref'])])
    for u,v in product(lattice(2),repeat=2):
        x,y,z,w=face(Fnet,u,v)
        a,b,c,d=face(Gnet,u,v);s=(u-F(1,2))**2;t=(v-F(1,2))**2
        assert (x,y,w)==(a,b,d) and 64*(5*w-z+c)==-9+612*s+484*t-2192*s*t
    rad=F(3,22)
    assert V(r['trim']['cw'][-1])==V(['1/2','1/2',rad,rad]) and 484*rad**2==9
    assert 612-484>2192*rad**2 and 612>2192/4
    assert all(((F(1,2)-x)/a)**2+((F(1,2)+b0-y)/b)**2>=1
               for x,y,a,b in map(V,r['trim']['cw']) for b0 in [-rad,rad])
    assert all(F(p[2])/F(p[3])-F(q[2])/F(q[3])>=0 for p,q in zip(Fnet['H'],Gnet['H']))
    print('mixed term and exact 3/22 trim threshold PASS')
def cost():
    c=read('Costs')
    for i,key in enumerate(('halfopen','closed_overlap')):
        C=c[key];tree=C['tree'];d=C['depth']
        def bounds(s):
            z=int(s or '0',2);den=2**len(s)
            return F(z,den),F(z+1,den)
        def label(q):
            s,n,x,y=q;xl,xh=bounds(x);yl,yh=bounds(y)
            t=F(1,8);b=F(1,4)
            # Exact difference interval [xl-yh,xh-yl], open for standard prefixes
            l=xl-yh;r=xh-yl
            e=(l<=t and r>=-t) if i else (l<t and r>-t)
            h=(r>=b or l<=-b) if i else (r>b or l<-b)
            Z=set()
            for u,v in product(s or '01',n or '01'):
                if e:Z.add(1 if u==v else 2)
                if h:Z.add(2)
            assert len(Z)<2
            return sum(Z)
        leaves={}
        def descend(j,h):
            a=int(tree[j]);j+=1
            if a>=4:
                assert sum(map(len,h))<=d and label(h)==a-4
                leaves[tuple(h)]=a-4
            else:
                assert a>=2 or not h[a]
                for w in '01':
                    k=h[:];k[a]+=w
                    j=descend(j,k)
            return j
        assert descend(0,['']*4)==len(tree) and len(leaves)==C['leaf_count']
        h=F(1,8);A=C['lower'];U=A[0]['prefix']
        assert len(A)==5+i
        for j,s in enumerate(A):
            u,v,x,y=V(s['world']);assert 0<=x<=1 and 0<=y<=1
            assert abs(x-y)<=h or abs(x-y)>=2*h
            assert s['label']==(1 if u==v and abs(x-y)<=h else 2)==(1 if j==0 else 2)
            assert s['prefix'][:2]==[str(int(u)),str(int(v))]
            for b,t in zip(s['prefix'][2:],(x,y)):
                l,r=bounds(b);assert l<=t and (t<=r if i else t<r)
            P=s['prefix']
            if 1<=j<=4:
                k=j-1;assert all(U[l]==P[l] for l in range(4) if l!=k)
                n=0 if k<=1 else 2+i
                assert U[k][:n]==P[k][:n] and U[k][n]!=P[k][n]
            if j==5:assert [p[:4] for p in P]==[u[:4] for u in U]
        assert d==8+3*i==C['fixed_min']
        if i==0:
            for path in c['replays']:
                z=V(path['fields']);q=['']*4
                for a,w in path['trace']:
                    assert w==int(z[a]*(1 if a<2 else 2**(len(q[a])+1)))%2
                    q[a]+=str(w)
                assert leaves[tuple(q)]==path['label']
        print(key,len(leaves),'leaf certificates + lower tapes PASS',d)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('No -O')
    t=perf_counter();g=read('Network')
    dual(g,read('Proof'));details(g);peaks();extra();cost()
    print('Independent exact checks PASS, seconds',round(perf_counter()-t,3))
