"""Export actual bicubic homogeneous control arrays, not point samples."""
from Gate43 import val,typ,F,Path,json,product,at,base,result
from Vector43 import fullnet
import gzip
def shell(z,x):
    m,n=z['shape'];A=[[None]*(3*n+1)for _ in range(3*m+1)]
    t=[F(0),F(2,3),F(2,3),F(0)];u=[F(0),F(0),F(2,3),F(0)]
    for k,p in enumerate(z['poles']):
        s=k%m;r=k//m
        a,w,Q=[val(typ(p[f]),x)for f in ('rim','weight','moment')]
        for i,j in product(range(4),repeat=2):
            cx=F(4,m);cy=F(2,n)
            l=cx*(s+F(i,3));h=cy*(r+F(j,3))
            l0=cx*(s*t[i]+u[i]);h0=cy*(r*t[j]+u[j])
            d=a+(w-a)*t[i]*t[j]
            v=4*a+(Q-4*a)*t[i]*t[j]
            q=[a*l+(w-a)*l0*t[j],a*h+(w-a)*t[i]*h0,(a*l*h+(w-a)*l0*h0)/100+v/1000,d]
            old=A[3*s+i][3*r+j]
            assert old is None or old==q
            A[3*s+i][3*r+j]=q
    return A
def knots(k):return [0]+[i for i in range(k+1)for j in range(3)]+[k]
def run():
    Z={d['name']:d for d in json.loads(Path('Input43.json').read_bytes())};out=[]
    for r in json.loads(Path('Gates43.json').read_bytes()):
        z=Z[r['name']]
        for kind in ['code','same']:
            if kind not in r['localPairs']:continue
            good,bad,site=r['localPairs'][kind]
            out.append(dict(name=r['name'],contract=r['contract'],kind=kind,site=site,
                   knots=[knots(k)for k in z['shape']],nets=[shell(z,list(map(F,x)))for x in [good,bad]]))
    # Complete vector nets at one allowed weight, plus the mode indices at fixed old history.
    Y=json.loads(Path('VectorInput43.json').read_bytes());w=F(63,64)
    V=[fullnet(Y,tuple(map(F,s['key'])),w) for s in json.loads(Path('Vector43.json').read_bytes())]
    z=Z['below']
    from Gate43 import systems
    L=systems(z,False)['good']
    one=[result({k:v for k,v in L.items()if not k.startswith('g')or k=='g'+str(j)})['point']for j in range(len(z['poles']))]
    P=dict(gates=out,vector=V,weight=w,local=one)
    Path('Nets43.json.gz').write_bytes(gzip.compress(json.dumps(P,default=str,separators=(',',':')).encode(),mtime=0))
    print('scalar pairs',len(out),'vector sources',len(V),'individual patch-compatible sources',len(one))
if __name__=='__main__':run()
