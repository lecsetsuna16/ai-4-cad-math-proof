from Verify45 import *
from math import comb
import csv
def subsets(T):
    A=set(m for p,z,m in T['cuts'])
    req=sum(c for c in A if c.bit_count()==1);I=list(idx((2**27-1)^req))
    ok=[0]*28
    for z in range(2**len(I)):
        s=req+sum(1<<I[j]for j in idx(z))
        if all(c&s for c in A):ok[s.bit_count()]+=1
    n=next(i for i,v in enumerate(ok)if v)
    assert n==len(T['chosen'])
    print('forced',req.bit_count(),'survivor subsets',2**len(I),'minimum at least',n,'still possible at min',ok[n])
def encode(L,S,p,half=False):
    i=[L.index(v)for v in S];m=len(i);w=(len(L)-1).bit_length()
    z=0
    for k in sorted(i):z=z*2**w+k
    out=bytes([p,m])+z.to_bytes((w*m+7)//8,'big')
    j=[int.from_bytes(out[2:],'big')>>(w*(m-k-1))&((1<<w)-1)for k in range(m)]
    assert sorted(i)==j
    return [len(L),m,w*m,(comb(len(L),m)-1).bit_length(),len(out),out.hex()]
def run():
    curves=[];N=0
    for k in ['Grid512','Grid256','Grid128','Grid32','Grid20','Ring32','Ring50','Ring10']:
        T=load(k);A=pts(T['menu']);P=Path(k+'.json.gz')
        if not T['failed']:
            C=encode(A,[A[i]for i in T['chosen']],4)
            if k.startswith('Ring'):subsets(T)
        else:
            assert any(c==0 for q,y,c in T['cuts'])
            C=[len(A),'impossible','','','','']
        N+=len(T['cuts'])
        curves.append([k,T['h'],*C,len(T['steps']),T['calls'],len(T['cuts']),P.stat().st_size])
    assert N==433
    for fn in ['Free44','Grid44']:
        T=read(fn+'.json')
        assert all(Q(119,32)<=5+Q(2*a-d-c,d+a)<Q(159,32)for a,b,c,d in T['lower'])
    for c in [Q(1,8),Q(7,64)]:
        a=Q(1,4)
        assert 4<7-(4+c)/(1+2*a)<Q(19,4)
        assert Q(119,32)<=5+(2*a-1-c)/(1+a)<Q(159,32)
        Z=lambda u,v:5+(2*a*(u+v)-u*u-v*v-c)/(1+a*(u+v))
        if c==Q(7,64):
            assert all(Z(x,y)<=5 for x,y in menu(8)) and Z(Q(5,16),Q(1,4))>Q(501,100)
        else:assert 2*a*a<=c
    for k in ('A','B'):
        n,p=read('Spec45.json')['tables'][k]
        S=[(Q(i,n),Q(j,n))for i,j in p]
        A=[(Q(i,n),Q(j,n))for i,j in itertools.product(range(n//2+1),repeat=2)
           if i+j and keep(Q(i,n),Q(j,n))]
        C=encode(A,S,n.bit_length()-1)
        if k=='A':assert bytes([64,7]).hex()+C[-1][4:]=='400701f09c9a743e9e997b7a'
        curves.append([k,'see layer',*C,'','','',''])
    T=load('Bridge45')['proof']
    curves.append(['p5','1/256',*encode(menu(32),pts(T['sites']),5),'','','',Path('Bridge45.json.gz').stat().st_size])
    with open('Costs45.csv','w',newline='',encoding='utf8')as f:
        c=csv.writer(f);c.writerow(['plan','delta_um','menu','sites','index_bits','rank_bits','wire_bytes','example_hex_v2','blocks_tried','LP_suggestions','cuts','archive_B']);c.writerows(curves)
    print('old 56,98 and 3-bit lower bounds still satisfy the absolute XYZ prefix')
if __name__=='__main__':run()
