"""No use of the allocation/search code. Certify the sorted plans by all original (w,r) cells."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import csv,json
if not __debug__:raise ValueError("keep assertions on")
def intervals(a,b):
    x=80*F(1,1<<a[0]);y=F(1,1<<a[1]);z=3*F(1,1<<a[2])
    for u,v,p,q in ((x,y,0,1),(x,z,0,2),(y,z,1,2)):
        assert u!=v
        L,H=b[p,q]
        assert (u>v and L*(1<<a[q])>1<<a[p])or(u<v and H*(1<<a[q])<1<<a[p])
def verify_row(row):
    d,e,r=[int(row[k])for k in 'hwr']
    G=F(row['gamma']);n,p=G.numerator,G.denominator
    H,W,R=1<<d,1<<e,1<<r
    def test(j,k):
        b=(47*W+j)*R;a=(15*R+k)*W
        # s=3H - height index; 2H+1 <= s <= 3H. Strict comparisons at both open extrema.
        lo=16*b*H*p//((5*p-n)*(a+b+W))+1
        hi=1+(16*(b+R)*H*p-1)//((5*p+n)*(a+b+R))
        return max(lo,2*H+1)>min(hi,3*H)
    for j in range(W):
        for k in range(R):assert test(j,k)
    I,J,K=[int(row[x])for x in ('ph','pw','pr')]
    assert 0<=I<H and 0<=J<W and 0<=K<R
    lo=[F(8*I,H),F(47*W+J,63*W),F(15*R+K+1,63*R)]
    hi=[F(8*(I+1),H),F(47*W+J+1,63*W),F(15*R+K,63*R)]
    def peak(z):
        h,w,u=z;return 128*w/((w+u)*(24-h))
    def code(z):
        h,w,u=z
        return [min(H-1,H*h//8),W*(63*w-47)//1,R*(63*u-15)//1]
    assert min(5-peak(lo),peak(hi)-5)==G
    g=G*(1-F(1,2**20))
    for k in range(2,65):
        A,B=[[s+(v-s)*F(1,1<<k)for s,v in zip(x,y)] for x,y in [(lo,hi),(hi,lo)]]
        if peak(A)<=5-g and peak(B)>=5+g:
            assert code(A)==code(B)==[I,J,K]
            return [g,A,B,peak(A),peak(B)]
    raise ValueError('failed strict witness')
def run():
    b={}
    # mixed finite secant bounds, m in [19/4,21/4].
    b[0,1]=(F(19*62**2,4*16*16),F(21*64**2,4*16*15))
    b[0,2]=(F(19*62**2,4*16*48),F(21*64**2,4*16*47))
    b[1,2]=(F(15,48),F(16,47))
    for k,s in zip([(0,1),(0,2),(1,2)],[6,4,-2]):
        l,u=b[k];assert F(2)**s<l<=u<F(2)**(s+1)
    assert F(1504,315)>F(19,4) and F(1536,315)<F(21,4)
    assert F(1,47)-F(1,64)<F(1,160)
    assert 16*F(142,3)/((63+F(1,3)-F(2,3))*(3-F(137,235)))==5
    rows=list(csv.DictReader(Path('Budget47.csv').open()))
    assert len(rows)==34
    # Use the eventual 3-cycle directly, no priority queue.
    proofs=[]
    for k,t in enumerate(rows):
        if k<6:p=(k,0,0)
        elif k==6:p=(5,0,1)
        else:
            m,r=divmod(k-7,3);p=(m+6+(r==2),m,m+1+(r>0))
        assert int(t['B'])==k and tuple(int(t[q])for q in 'hwr')==p
        intervals(p,b)
        proofs.append(verify_row(t))
    print('independent all-column tests:',sum(int(t['pairs'])for t in rows),'witness pairs',len(proofs))
    golden=Path('Origin47.txt')
    if golden.exists():
        entries=[F(t.split()[-1])for t in golden.read_text().splitlines()if t[:1].isdigit()]
        assert entries==[F(t['gamma'])for t in rows]
        print('matches 34 supplied regression values after independent audit')
    out=[]
    for i,(P,C)in enumerate([(64,2),(64,4),(128,4)]):
        const=(F(25*63,16*47*P)+F(80,63*47)+F(5,63*C))/2
        slope=F(-256*P,5*63**2)
        assert slope.denominator==19845 and const>F(1,64)
        out.append([7+i,P,C,const,slope])
    Path('Bounds47.json').write_text(json.dumps(dict(witness=proofs,ratios=list(b.values()),period=out),default=str,indent=1)+'\n')
    print('limiting constants and rational lattice slopes',out)
if __name__=='__main__':run()
