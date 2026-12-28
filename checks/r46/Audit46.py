"""End-to-end consistency checks for the algebraic certificate, the disk subfamily and the messages."""
from Check46 import *
from math import comb
import csv
def sources():
    info=json.loads(Path("NoSeven46.json").read_bytes());h=Q(info['rho'])
    assert h==Q(2,25)and len(info['nets'])==112
    def basis(x):return (1-x)**2,2*x*(1-x),x*x
    for row in info['nets']:
        x,y,a,b,c,L=map(Q,row)
        v=[]
        for i,j in product(range(3),repeat=2):
            w=1+(i*a+j*b)/2
            z=5*w+a*i+b*j-(i==2)-(j==2)-c
            t=5*w+L*(i*x+j*y-(i==2)-(j==2))-c
            assert abs(t-z)<=h*w and (0<i+j<4 or t==z)
            if i==2 and j==0:assert Q(119,32)<=t/w<Q(159,32)
            v.append(t)
        def check(q):
            u,v1=q
            G=sum(b*z for b,z in zip([l*r for l in basis(u)for r in basis(v1)],v))
            D=1+a*u+b*v1
            assert G-5*D==L*(2*x*u+2*y*v1-u*u-v1*v1)-c
            return G/D
        p=(max(x,0),max(y,0))
        for q in product([Q(0),Q(2,7),Q(1)],repeat=2):check(q)
        assert keep(p) and check(p)>T
        d=check((Q(1),Q(1)))
        assert round(8*(d+max(-Q(5,16),min(Q(5,16),Q(35,8)-d))))==35
    print('disk nets: 112 strict witnesses, 112 heights, two fixed corners, full old code')
    V=json.loads(Path('Free44.json').read_bytes())['lower']
    assert len(V)==56 and all(Q(119,32)<=5+Q(2*a-d-c,d+a)<Q(159,32)for a,b,c,d in V)
    print('56 continuous lower nets pass extra XYZ cells')
def fmt(S,n):
    A=[(Q(i,n),Q(j,n))for i,j in product(range(n//2+1),repeat=2) if i+j and keep((Q(i,n),Q(j,n)))]
    w=(len(A)-1).bit_length()
    z=0
    for t in sorted(A.index(p)for p in S):z=(z<<w)+t
    data=bytes([n.bit_length()-1,7])+z.to_bytes((7*w+7)//8,'big')
    assert {A[z>>(w*i)&(2**w-1)]for i in range(7)}==set(S)
    return [n,len(A),7*w,(comb(len(A),7)-1).bit_length(),len(data),data.hex()]
def main():
    sources()
    rows=[]
    for tag,N,H in [('A',64,None),('B',256,None),('C',256,Q(31,5000)),('D',512,Q(4,625))]:
        if H is not None:
            tree=load(tag+'46')
            K=list(map(pt,tree['sites']))
            assert len(K)==7 and len(set(K))==7
            print(tag,prove(tree,K,H,H))
        else:K=table(tag)
        rows.append([tag,*fmt(K,N),';'.join('%s/%s'%(int(x*N),int(y*N))for x,y in K)])
    with open('Addresses46.csv','w',newline='')as f:
        w=csv.writer(f);w.writerow(['plan','denom','dictionary','bits','combination_bits','bytes_v2','hex','integer_u/v_pairs']);w.writerows(rows)
    print('new address tables',rows)
    for L in json.loads(Path('Limits46.json').read_bytes()):
        tree=load(L['name']+'-Tail'+str(L['k']))
        # Geometric orientation reversal of the two edge rectangles preserves the basic model.
        for p,leaf in tree['leaves'].items():
            if leaf=='edge':
                a=b=0;n=1
                for j in p:a,b,n=2*a+int(j)//2,2*b+int(j)%2,2*n
                assert all(keep((Q(a+i,n),Q(b+k,n)))for i,k in product(range(2),repeat=2))
if __name__=='__main__':main()
