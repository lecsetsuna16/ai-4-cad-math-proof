"""Check the two independent receivers. Source oracles do not choose fields."""
from Receiver47 import decide,budget
from Factor47 import query
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
from math import prod
import csv,json
def word(x,k):
    v=1<<k
    return min(v-1,x*v//1)%2
def panel(P):
    H,W,R=P
    assert 0<=H<=8 and 47<=63*W<48 and 15<=63*R<16
    def net(i,j):
        z=8 if (i,j)==(1,1) else H if (i,j)==(1,2) else Q(0)
        return [i,j,Q(z)/1000,W if i==1 else Q(1)]
    grid=[net(i,j)for i,j in product(range(4),repeat=2)]
    # Evaluate at the algebraic maximiser through the two first knot spans.
    u=R/(1+R);v=8/(24-H)
    def B(t,r):
        z=t/r;assert 0<=z<=1
        return [(1-z)**2,2*z*(1-z)+(1-r)*z*z,r*z*z,Q(0)]
    V=[a*b for a in B(u,R)for b in B(v,Q(1,2))]
    M=sum(k*1000*z*w for k,(_,_,z,w)in zip(V,grid))/sum(k*p[3]for k,p in zip(V,grid))
    assert M==128*W/((W+R)*(24-H))
    return M,grid,[u,v]
def get(P,g):
    M,G,U=panel(P);h,w,r=P
    fields=dict(h=h/8,w=63*w-47,r=63*r-15)
    assert abs(M-5)>=g
    req='';bits=''
    while True:
        a=decide(g,bits)
        if a['status']!='mixed':break
        req+=a['next'];bits+=str(word(fields[req[-1]],req.count(req[-1])))
    assert a['status']==('pass' if M<5 else 'reject')
    return dict(fields=P,margin=g,requests=req,replies=bits,status=a['status'],peak=M,site=U,net=G)
def run():
    T=json.loads(Path('Bounds47.json').read_bytes())
    for n,(g,A,B,l,h) in enumerate(T['witness']):
        for P,M in ((A,l),(B,h)):
            peak=panel(tuple(map(Q,P)))[0]
            assert peak==Q(M) and abs(peak-5)>=Q(g)
    rows=list(csv.DictReader(open('Budget47.csv')))
    for b in [1,2,7,19,33]:
        g=Q(rows[b]['gamma'])
        assert budget(g)==next(i for i,row in enumerate(rows)if Q(row['gamma'])<=g)
    n=Q(1,20)
    x=get((Q(9,2),Q(47,63),Q(11,45)),n)
    y=get((Q(151,32),Q(191,252),Q(5,21)),n)
    assert [x['replies'],y['replies']]==['1001000','1001001']
    assert x['requests']==y['requests']=='hhhhhrh'
    Path('Example47.json').write_text(json.dumps([x,y],default=str,indent=1)+'\n')
    S=json.loads(Path('Supports47.json').read_bytes());N=[]
    cases=json.loads(Path('FactorWitness47.json').read_bytes())
    for name,i,j,b,a,z,V,g in cases:
        for v,H in zip([a,z],V):
            msg=['']*len(v)
            for _ in range(240):
                k=query(S[name],msg)
                if isinstance(k,str):break
                msg[k]+=str(word(Q(v[k]),len(msg[k])+1))
            assert k==('pass' if Q(H)<0 else 'reject')
            N.append(sum(map(len,msg)))
    print('full old panels',len(rows)*2,'example',x['requests'],x['replies'],y['replies'])
    print('factor replays',len(N),'min/max diagnostic reply lengths',min(N),max(N))
if __name__=='__main__':run()
