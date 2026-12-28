"""Recreate finite disk exclusion, and certify symmetric alternatives without a floating-point optimiser."""
from NoSeven46 import Q,disks,masks,impossible
from Tail46 import Prover,pack,json,Path
def canon():
    V=[[Q(z).limit_denominator(10**6)for z in w[:2]+w[3:]]for w in json.loads(Path('Disk80.json').read_bytes())]
    for w in V:
        x,y,a,b,c,L=w
        u=max(x,0);v=max(y,0)
        w[4]=min(Q(1,4),3*(a+b)-1,L*(2*x*u+2*y*v-u*u-v*v)-Q(1,100)*(1+a*u+b*v))-Q(1,10**7)
    S=masks(disks(V,Q(2,25)));Y=2**len(V)-1;assert impossible(S,Y,True)
    # A short thinning pass. It is not a minimum-witness claim.
    for i in range(0,len(V),5):
        p=Y&~(31<<i)
        if impossible(S,p):Y=p
    V=[r for j,r in enumerate(V)if Y>>j&1]
    print('kept',len(V))
    Path('NoSeven46.json').write_text(json.dumps(dict(rho='2/25',nets=V),default=str,separators=(',',':'))+'\n')
def checktable(seed,N,r,key):
    t=[Q(i,N)for i in seed]
    S=[(t[0],t[0])]+[tuple(row) for i in (1,3,5)for row in (t[i:i+2],t[i:i+2][::-1])]
    z=Prover(S,r,r,limit=13).solve()
    assert z;pack(key,z)
def run():
    checktable((81,10,105,34,67,48,112),256,Q(31,5000),'C46')
    checktable((162,20,210,69,135,96,224),512,Q(4,625),'D46')
    canon()
if __name__=='__main__':run()
