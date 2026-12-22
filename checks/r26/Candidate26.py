"""A precommitted UV design for the synthetic family in Research-25 section 4.1.
Python 3.11+. No CAD software, external packages, hidden measurements or training.
All decisions use integer or Fraction comparisons; U^2 suffices for the square-root map.
"""
from fractions import Fraction as F
from math import isqrt,ceil
from pathlib import Path
import json
if not __debug__:raise RuntimeError('enable assertions')
G=F(1,10**7)
T=F(5)
K=F(5,2)
LOW,HIGH=F(1,32),F(31,32)
def round_sqrt(z):
    i=isqrt(z.numerator//z.denominator)
    if 4*z>(2*i+1)**2 or (4*z==(2*i+1)**2 and i%2):i+=1
    return i

class Chart:
    def __init__(self,p):
        self.p=p
        self.promise=p==11
        self.n=N=1<<p
        self.a=N//32
        self.b=N-self.a
        self.M=M=(self.b-self.a)*(N-2)
        self.h=(7+G*G)/(M-F(1,2)) if self.promise else F(1,M)
        self.o=9 if self.promise else 3
        self.e=53 if self.promise else 7
        assert self.o+(M-1)*self.h<(16 if self.promise else 4)<=self.o+M*self.h
        # Range and monotonicity. For fixed v, w increases strictly with u.
        # U is strictly increasing in w. Both outer strips interpolate to 0 and 1.
        assert 0<self.mid_U2(LOW,F(0))<self.mid_U2(HIGH,F(1))<1
        for v in [F(0),F(1,2),F(1)]:
            assert self.U2(F(0),v)==0 and self.U2(F(1),v)==1
            assert self.U2(LOW,v)==self.mid_U2(LOW,v)
            assert self.U2(HIGH,v)==self.mid_U2(HIGH,v)
        # For U in [0.62, 1], bound gradients of K/U or (K/U)^2.
        assert self.U2(*self.address(M-1))>=F(5,8)**2
        assert F(5,8)-F(1,2**31)>F(62,100)
        der=2*K*K/F(62,100)**3 if self.promise else K/F(62,100)**2
        assert der<self.e
        # Check every row's first/last columns. The address index increments by
        # one in each row and at the next row boundary, covering 0..M-1.
        prev=-1
        for i in range(self.a,self.b):
            first=(i-self.a)*(N-2)
            last=first+N-3
            assert first==prev+1
            for j,z in [(1,first),(N-2,last)]:
                assert self.w(F(i,N),F(j,N))==F(z,M)
            prev=last
        assert prev==M-1
    def w(self,u,v):
        return (u-LOW+(v-F(1,self.n))/(self.n-2))/(HIGH-LOW)
    def mid_U2(self,u,v):
        t=self.o+self.M*self.h*(1-self.w(u,v))
        return K*K/(t if self.promise else t*t)
    def U2(self,u,v):
        if u<LOW:return (u/LOW)**2*self.mid_U2(LOW,v)
        if u>HIGH:
            # Not used for queries; endpoints have known values. Else compute
            # symbolically by the continuous extension in the note.
            if u==1:return F(1)
            raise ValueError("design uses the central strip only")
        return self.mid_U2(u,v)
    def address(self,k):
        assert 0<k<self.M
        i,j=divmod(self.M-k,self.n-2)
        return F(i+self.a,self.n), F(j+1,self.n)
    def tol(self,internal):
        return F(self.e,2**(internal+1)) if internal else F(0)
    def diameter(self,internal):
        eps=self.tol(internal)
        if self.promise:
            # The closest sum-bin midpoint to T^2+G^2 is h/2 away.
            assert 18+(self.M-F(1,2))*self.h==T*T+G*G
            slack=self.h/2+2*eps
            assert slack<2*T*G
            return 'one_sided_squared_excess_nm2',slack
        width=self.h+2*eps
        assert 2*width**2<G**2
        return 'diameter_squared_nm2',2*width**2
    def lower(self):
        # Each XYZ location has at most one X transition while x varies in [3,4].
        width=(20*G if self.promise else 10*G+G*G)
        length=(7-10*G+G*G if self.promise else F(7))
        need=ceil(length/width)-1
        assert ((1<<(self.p-1))-1)**2<need
        return need
    def receive(self,ask,internal=0):
        memo={}
        def index(axis):
            left,right=0,self.M
            while right-left>1:
                k=(left+right)//2
                if k not in memo:memo[k]=ask(*self.address(k))
                if memo[k][axis]>=3:left=k
                else:right=k
            return left
        i,j=index(0),index(2)
        assert len(memo)<=2*(self.M-1).bit_length()
        if self.promise:
            label='pass' if 18+(i+j+1)*self.h<T*T+G*G else 'fail'
        else:
            err=self.tol(internal)
            a=sum(max(F(3),3+k*self.h-err)**2 for k in (i,j))
            b=sum(min(F(4),3+(k+1)*self.h+err)**2 for k in (i,j))
            label='pass' if b<=25 else 'fail' if a>25 else 'review'
        return label,len(memo)
    def simulate(self,x2,y2,internal):
        assert 9<=x2<=16 and 9<=y2<=16
        if self.promise:
            assert x2+y2<=(T-G)**2 or x2+y2>=(T+G)**2
        def ask(u,v):
            # Oracle for the registered physical displacement (xU,0,yU).
            f=self.U2(u,v)
            if internal:
                f=F(round_sqrt(f*2**(2*internal)),2**internal)**2
            return (round_sqrt(f*x2),0,round_sqrt(f*y2))
        z=x2+y2
        label,n=self.receive(ask,internal)
        if label=='pass':assert z<=25
        elif label=='fail':assert z>25
        else:assert not self.promise and (T-G)**2<z<(T+G)**2
        return n
    def run(self,internal):
        kind,val=self.diameter(internal)
        counts=[]
        for i in range(33):
            x=F(3)+F(i,32)
            targets=[F(9),F(16)]
            for d in (-2,-1,0,1,2):
                if d or not self.promise:targets.append((T+G*d)**2-x*x)
            for y2 in targets:
                if 9<=y2<=16 and (not self.promise or y2+x*x<=(T-G)**2 or y2+x*x>=(T+G)**2):
                    counts.append(self.simulate(x*x,y2,internal))
        # Address and half-integer tests, including near both ends.
        for k in [1,2,self.M//2,self.M-2,self.M-1]:
            U2=self.U2(*self.address(k))
            z=self.o+k*self.h
            assert U2*(z if self.promise else z*z)==K*K
            assert round_sqrt(K*K)==2
            # With y^2=9 the last x^2 threshold puts the item in the excluded
            # grey band. Use 10 to keep these tie tests within the promise.
            counts.append(self.simulate(z if self.promise else z*z,F(10),internal))
        return dict(contract='promise' if self.promise else 'review',p=self.p,interior_positions=self.M,
                    internal_U_bits=internal or 'exact',tests=len(counts),max_seen=max(counts),
                    queries_upper=2*(self.M-1).bit_length(),addresses_required_ge=self.lower(),
                    bound_kind=kind,bound_exact=str(val),bound_decimal=float(val))
if __name__=='__main__':
    report=[]
    for p in (12,11):
        C=Chart(p)
        for t in (0,30):
            r=C.run(t)
            report.append(r)
            print(r)
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf8')
