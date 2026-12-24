"""Independent integer checks. The two dimensions of a dyadic cell have ratio 2:1."""
from fractions import Fraction as Q
import json
from pathlib import Path
from itertools import product
from math import comb
if not __debug__:raise RuntimeError
def check():
    T=json.loads(Path('Peak42.json').read_bytes())
    c=T['coef'];n=len(c)-1;B=T['scale']
    assert n==4096 and 2*c[0]==11*B and 5*c[-1]>22*B
    for i,(a,b)in enumerate(zip(c,c[1:])):
        assert a>=b and 2*n*(a-b)<=320*B
        d=b-a
        assert abs(n*(2*d+(4*i*(b-2*a+c[i-1])if i else 0)))<=320*B
    # Binomial recurrence, scaled at q=(0.31)^2. No inputs from generator except the coefficients.
    p=961;m=200000;v=(m-p)**n;z=0
    for i,a in enumerate(c):
        z+=v*a
        if i<n:
            v,r=divmod(v*(n-i)*p,(m-p)*(i+1));assert not r
    assert v==p**n and 5*z<24*B*m**n
    assert -((-z*10**12)//(B*m**n))==T['trace'][-1]['cap_upper_pico_um']
    print('degree in squared distance',n,'spectral bound 16, high outside <=',T['trace'][-1]['cap_upper_pico_um'],'/ 1e12')
    packing=[(Q(1,8)+Q(5,16)*(j%2)+Q(5,8)*i,Q(1,10)+Q(11,20)*j)
             for j in range(4)for i in range(7-j%2)]
    assert len(packing)==26 and all(0<x<4 and 0<y<2 and
        min((4*x-t)**2+(8*y-t)**2 for t in [4,12])>1 for x,y in packing)
    assert all((x-u)**2+(y-v)**2>Q(62,100)**2 for x,y in packing for u,v in packing if (x,y)!=(u,v))
    print('continuous packing',len(packing))
    for R in json.loads(Path('Cover42.json').read_bytes()):
        b=R['b'];N=1<<b;A=R['addresses'];cert=dict(R['leaves'])
        assert len(cert)==len(R['leaves']) and len(A)==len(set(map(tuple,A)))
        def valid(i,j):return 0<=i<=N and 0<=j<=N and all(
                 (16*i-t*N)**2+(16*j-t*N)**2>=N*N for t in [4,12])
        assert all(valid(*p)for p in A)
        def walk(q='',x=0,y=0,L=1):
            if q not in cert:
                assert len(q)<=12
                return max(walk(q+str(i),2*x+i//2,2*y+i%2,2*L)for i in range(4))
            j=cert.pop(q)
            if j<0:
                assert j in (-1,-2);a=-8*j-4
                assert max((16*i-a*L)**2 for i in (x,x+1))+max((16*i-a*L)**2 for i in (y,y+1))<L*L
                return Q(0)
            i,h=A[j]
            z=16*max((i*L-a*N)**2 for a in (x,x+1))+4*max((h*L-a*N)**2 for a in (y,y+1))
            assert 80*z<=7*(L*N)**2
            return Q(z,(L*N)**2)
        assert walk()==Q(R['max_sq']) and not cert
        if b==3:
            assert set(map(tuple,A))=={(i,j)for i,j in product(range(N+1),repeat=2)if valid(i,j)}
            def interior(x,y):
                return 0<x<4 and 0<y<2 and all((4*x-t)**2+(8*y-t)**2>1 for t in [4,12])
            for a,w in zip(A,R['witness'],strict=True):
                x,y=map(Q,w);assert interior(x,y)
                close=[[i,j]for i,j in A if (x-Q(i,2))**2+(y-Q(j,4))**2<Q(961,10000)]
                assert close==[a]
            # Real-valued lower packing via a wider .36 mm cap. All 36 peaks are legal.
            used=set()
            for i in range(9):
                for j in range(4):
                    x=Q(i,2) if 0<i<8 else Q(1 if i==0 else 399,100)
                    y=Q(13+50*j,100);assert interior(x,y)
                    ids={(u,v)for u,v in A if (Q(u,2)-x)**2+(Q(v,4)-y)**2<Q(9,25)**2}
                    assert ids and not used.intersection(ids);used.update(ids)
            # b=2 even the whole real menu cannot detect a fixed rational cap.
            # q is squared mm distance. F(q)=4.5+(1-q/20)^104.
            assert Q(63,64)**104<=Q(1,5)and 2*Q(204,207)**102<1
            assert 2*104<=20*16
        print('physical boxes and all exclusions checked at b',b)
if __name__=='__main__':check()
