"""Independent reconstructions of the 4x4 patch test. Exact projected tasks, f32 at input and arithmetic."""
from fractions import Fraction as R
from pathlib import Path
from struct import pack,unpack
import csv,math,itertools,json
def num(x):return unpack('!f',pack('!f',float(x)))[0]
def code(t,b):
    m=(1<<b)-1
    a=num(num(num(t*2-1)+1)*m)/2
    return int(min(m,max(0,a)))
def legacy(t,b):return ((1<<b)-1)*t//1
def single(h,i,j,w):
    z=(8 if j==1 else h if j==2 else 0)if i==1 else 0
    return (R(i,3),R(j,3),(R(z)+(2246 if w else 1496))/3000,R(3,4)if i==1 else R(1))
def flat(h,b,w):
    p=[]
    for i,j in itertools.product(range(10),repeat=2):
        val=single(h,i,j,w)if max(i,j)<4 else (0,)*4
        p.extend(code(k,b)for k in val)
    if w:
        # Five identical planar sides with 2x2 Euclidean nets in both cases.
        out=[p]
        for z in range(5):
            s=[]
            for i,j in itertools.product(range(10),repeat=2):
                if max(i,j)>1:s.extend([0]*4);continue
                x=3000*i;y=3000*j
                t=[(x,y,-1500),(0,x,-y//2),(3000,x,-y//2),(x,0,-y//2),(x,3000,-y//2)][z]
                s.extend(code(R(k,3000),b)for k in (t[0],t[1],t[2]+2246,3000))
            out.append(s)
        return sorted(out)
    return p
def level(t,b):
    m=min(2**b-1,int(t*2**b));return m
def norm(t):return (t+1496)/3000
def run():
    x,y,t=R(9,2),R(5),R(24,5)
    assert [R(96)/(24-h)for h in [x,y,t]]==[R(64,13),R(96,19),5]
    data=[]
    for w in [False,True]:
        for b in range(1,14):
            a,c=single(x,1,2,w)[2],single(y,1,2,w)[2]
            p,q=legacy(a,b),legacy(c,b)
            assert p==code(a,b)and q==code(c,b)
            assert (p==q)==(flat(x,b,w)==flat(y,b,w))
            data.append(['solid' if w else 'face',b,p,q,level(a,b),level(c,b)])
    out=json.loads(Path('Codes46.json').read_bytes())
    assert [v[1:]for v in data[:13]]==out
    for row in data:
        if row[1]>=10:print('codes',*row)
    with open('History46.csv','w',newline='')as f:
        a=csv.writer(f);a.writerow(['record','bits','old_good','old_bad','nested_good','nested_bad']);a.writerows(data)
    A=list(csv.DictReader(open('Ablation46.csv',encoding='utf8')))
    assert len(A)==26
    for s in A:
        k=s['change']
        assert (R(s['left_um'])>5)!=(R(s['right_um'])>5)if int(s['opposite']) else (R(s['left_um'])>5)==(R(s['right_um'])>5)
        if k=='near' or k=='height':
            assert s['Nurbs6']=='1'and s['Nurbs6_UV']=='1'and s['exactPullback']=='0'
        if k in ('insertion','transpose','homogeneous','trim_transpose','composite'):
            assert s['exactPullback']=='1' and s['opposite']=='0'
    for old in range(1,8):
        for fine in range(old,14):
            M,N=2**old-1,2**fine-1
            assert (N%M==0)==(fine%old==0)
            for i in range(1,M):
                b=R(i,M);near=b-R(1,2*M*N)
                if (b*N)%1:
                    assert legacy(b,fine)==legacy(near,fine) and legacy(b,old)!=legacy(near,old)
                else:assert legacy(b,fine)>legacy(near,fine)
            for b in (R(0),R(1),R(1,3),R(20,23),norm(x),norm(y)):
                assert level(b,fine)>>(fine-old)==level(b,old)
    # Lower and upper endpoints for the two actual responses under three scaling contracts.
    for mul,base,A in [(R(1,8),0,[3,5,3]),(R(21,1000),R(416,1000),[6,6,8]),(R(1,3000),R(1496,3000),[12,12,14])]:
        def interval(q,d):
            v=level(q*mul+base,d)
            return (R(v,2**d)-base)/mul,(R(v+1,2**d)-base)/mul
        assert next(d for d in range(21)if interval(x,d)!=interval(y,d))==A[0]
        assert next(d for d in range(21)if interval(x,d)[1]<=t)==A[1]
        assert next(d for d in range(21)if interval(y,d)[0]>t)==A[2]
    assert code(R(1,2),6)==31
    print('PASS nested boundaries, two full assembled arrays, old and new codes, prefix minima')
if __name__=='__main__':run()
