"""Check all controls by tensor interpolation, direct codes, geometry, old observation and decision paths."""
from CheckAtlas44 import *
import gzip
def ev(H,p):
    def basis(t):return [(1-t)**2,2*t*(1-t),t*t]
    v=[s*t for s,t in product(*map(basis,p))]
    return tuple(sum(a*b for a,b in zip(v,r))for r in zip(*H))
def srf(z,p):
    a,b,c=z;u,v=p;D=1+a*u+b*v
    return 4*u*D,2*v*D,F(2,25)*u*v*D+F(1,1000)*(5*D+2*a*u+2*b*v-u*u-v*v-c),D
def dist(A,p):
    u,v=p;x,y,z,w=ev(A,p)
    assert x==4*u*w and y==2*v*w and z>=F(2,25)*u*v*w
    return (z/w-F(2,25)*u*v)*1000
def bits(z,d):
    x,y,c=z
    return [f'0{int(t*(1<<k)):0{k}b}'[1:]for k,t in zip(d,(x,y,1-c))]
def run():
    P=json.loads(gzip.decompress(Path('Shell44.json.gz').read_bytes()))
    Z={};N={};Q={};T=read('Fine')
    for g in P['nets']:
        z=tuple(map(F,g['z']));net=[list(map(F,r))for r in g['homogeneous']]
        assert min(q[3]for q in net)>=1
        assert len(net)==9 and all(ev(net,q)==srf(z,q)for q in product(map(F,[0,'1/2',1]),repeat=2))
        assert F(19,4)<=net[0][2]*1000<5 and 1<=net[6][3]<F(3,2)and 1<=net[2][3]<F(3,2)
        assert bits(z,[1,1,2])==['0','0','11']
        e=F(g['oldError']);assert abs(e)<=F(5,16)and round(8*(e+dist(net,(1,1))))==g['oldReply']==35
        if 'witness'in g:
            p=tuple(map(F,g['witness']))
            assert all(0<=v<=1 for v in p)and above(*p)
            y=dist(net,p);assert y==F(g['reading'])>5+F(g['excessAbove'])
        elif not g['key'].startswith('paid'):assert not positive(z,0*F(1))
        k=g['key'];assert k not in Z
        N[k]=net;Z[k]=z;Q[k]=g
    assert len(Z)==143+56+98
    for mode in ('Free','Grid'):
        for i,x in enumerate(read(mode)['lower']):
            assert Z[mode+str(i)]==vec(x)and F(Q[mode+str(i)]['excessAbove'])==F(1,100)
    for i,r in enumerate(T):
        for j,v in enumerate(r['lower']):
            k=f'fine-{i}-{j}'
            assert Z[k]==vec(v)and F(Q[k]['excessAbove'])==F(r['t'])
    z=Z['all-grid-bad']
    assert not witness(z,menu(8)) and z[:2]==Z['base-good'][:2]
    for i,x in enumerate(P['oldCuts']):
        a,b,c=map(F,x);assert 0<=a<1 and 0<=b<1 and 0<c<=1
        bad=[j for j,v in enumerate([a<F(1,2),b<F(1,2),c<=F(1,4),4<7-(4+c)/(1+a+b)<F(19,4)])if not v]
        assert bad==[i]
    A,B=Z['packing0'],Z['packing1']
    assert sum((a-b)**2 for a,b in zip(A[:2],B[:2]))>4*(A[0]**2+A[1]**2-A[2])
    assert A==B[:2][::-1]+B[2:]
    X=[tuple(map(F,p))for p in P['triple']]
    assert all((x-F(1,4))**2+(y-F(1,4))**2==F(1,256)for x,y in X)
    assert [sum(c*t for c,t in zip((6,5,5),d))for d in zip(*X[:3])]==[4,4]
    for i,j in combinations(range(3),2):
        k=f'joined{i}{j}';a,b,c=Z[k]
        assert c==(a+b)/2-F(1,8)-F(1,256)-F(1,2048)and max(abs(s-F(1,4)) for s in [a,b])<=F(1,32)
        assert max(dist(N[k],X[r]) for r in [i,j])<5
    for k,x,y in P['mobile']:
        a=P['nets'][k]['key'];p=tuple(map(F,[x,y]))
        assert above(*p)and dist(N[a],p)==5+F(1,32)and not positive(Z[a],F(1,32))
    g=F(1,2048)
    for i in [1,2]:assert not positive(Z['paid'+str(i)],-g)
    assert not positive(Z['paid3'],F(0)) and dist(N['paid3'],X[0])==5
    assert positive(Z['paid0'],g)and positive(Z['paid4'],g)
    for i in range(5):assert bits(Z['paid'+str(i)],(11,11,7))==['01'+'0'*9]*2+['1110000']
    # For any adaptively chosen three bits there is a same-prefix pair on the paid0 path.
    for p,k in ((11,3),(12,0)):
        for seq in product(range(3),repeat=k):
            d=[p+seq.count(0),p+seq.count(1),7+seq.count(2)]
            G,B=('paid2','paid4') if p==12 else ('paid2' if d[2]==10 else 'paid1','paid0')
            assert bits(Z[G],d)==bits(Z[B],d)
    # Independent terminal proof. Admission of each leaf is tested at its actual end or a strict interior point.
    def leaves(p,t,d):
        if 'field'in t:
            assert t['field']==2
            return leaves(p,t['left'],d+'0')+leaves(p,t['right'],d+'1')
        x=F(1,4);y=x+F(1,2**p);l=F(1,8)-F(1+int(d,2),128*2**len(d));h=l+F(1,128*2**len(d))
        if t['stop']=='accept':
            assert not positive((y,y,l),g)and not positive((x,x,h),-g)
        else:
            assert t['stop']=='reject'and positive((x,x,h),-g)and positive((y,y,l),g)
        return [len(d)]
    for p,(cost,T0)in read('Receiver').items():
        assert max(leaves(int(p),T0,''))==cost=={11:4,12:1}[int(p)]
    print(len(Z),'actual homogeneous grids; 2 moving axes, all prefixes, triples, meters and certificates valid')
if __name__=='__main__':run()
