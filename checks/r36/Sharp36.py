"""Independent sharp cutoff for the fixed four-address development panel.
Original units are micrometres. Rational elimination at 0.0981, then one
positive normal and a cubic in the error half-width. No sign-engine imports."""
from fractions import Fraction as F
from itertools import product
from math import lcm,gcd
from pathlib import Path
import json
if not __debug__:raise RuntimeError('assertions required')
O=F(1);g=3*O/5;H=O/2
m=1-O/10**6;peak=F('0.0981')
D=[(O/512,2*O/512),(2*O/512,O/512),(O/512,3*O/512),(3*O/512,O/512)]
def effect(s):
    a=5*O/4;b=s/5
    return [(a,b),(-b,a),(b-a,-a-b)]
def inv(k,e,high):
    v=k+(1 if high else -1)*(H+e)
    return (max if high else min)(v,v/m)
def inequalities(K,e,high):
    # Only the upper cuts at the high boundary, lower cuts at the low one.
    side=1 if high else -1;s=side*g
    for k,(p,q),(x,y) in zip(K,effect(s),D):
        b=inv(k,e,high)
        yield (side*(p-b*x),side*(q-b*y),side*(b-s),bool(k%2))
def feasible(rows):
    # Close odd cuts at the preliminary screening step, if requested separately.
    lo=[];hi=[];rest=[]
    for a,b,c,f in rows:
        if not b:rest.append((a,c,f))
        else:(lo if b<0 else hi).append((a/abs(b),c/abs(b),f))
    for (a,c,f),(d,t,q) in product(lo,hi):rest.append((a+d,c+t,f or q))
    low=[];high=[]
    for k,r,f in rest:
        if k==0:
            if r<0 or r==0 and f:return False
        elif k>0:high.append((r/k,f))
        else:low.append((r/k,f))
    return all(l<u or l==u and not(f or q) for (l,f),(u,q) in product(low,high))
prior=[(O,0,1,False),(-O,0,1,False),(0,O,1,False),(0,-O,1,False),
       (O,-O,3*H,False),(-O,O,3*H,False)]
def allowed(K,high,e):
    return feasible(prior+list(inequalities(K,e,high)))
def decode(K):
    # below critical, assign the exception to low. Requires promised source.
    if K==(1,1,-2):return 'pass'
    A,B=allowed(K,False,peak),allowed(K,True,peak)
    assert not(A and B)
    return 'pass' if A else 'reject' if B else 'outside-outer-bound'
def det(a,b):return a[0]*b[1]-a[1]*b[0]
def pieces(e):
    # Affine extensions of the high cuts, valid for 0<=e<=0.0981.
    U=[(1+H+e)/m,(1+H+e)/m,-1-H+e]
    V=[(a-c*x,b-c*y,c-g)for (a,b),(x,y),c in zip(effect(g),D,U)]
    p=[det(V[i-2],V[i-1]) for i in range(3)]
    for j in (0,1):assert sum(t*a[j]for t,a in zip(p,V))==0
    P=sum(t*a[2]for t,a in zip(p,V))
    A,B,_=V
    x=A[2]*B[1]-A[1]*B[2];y=A[0]*B[2]-A[2]*B[0]
    return [P,*p,x,y]
def coefficients(fn):
    # At most cubic, use centred differences. Order 1,e,e^2,e^3.
    a=fn(F(0));b=fn(O);c=fn(-O);d=fn(F(2))
    h=(b+c)/2-a;j=(d-a-4*h-(b-c))/6
    return [a,(b-c)/2-j,h,j]
def value(p,x):return sum(q*x**i for i,q in enumerate(p))
def enclose(p,L,R):
    assert 0<=L<R
    return (sum(min(q*L**i,q*R**i)for i,q in enumerate(p)),
            sum(max(q*L**i,q*R**i)for i,q in enumerate(p)))
def receipts(s,x,y):
    A=effect(s);F0=[(s+u*x+v*y)/(1+p*x+q*y) for (u,v),(p,q) in zip(A+[A[2]],D)]
    return F0
def main():
    assert (1+F(5,4)+O/5)*512/509+peak<F(7,2)
    assert F(7,2)*128/127+peak<F(9,2)
    tests=list(product(range(-3,4),range(-3,4),range(-4,5)))
    both=[k for k in tests if allowed(k,True,peak) and allowed(k,False,peak)]
    assert both==[(1,1,-2)]
    L=F('0.098');R=peak
    cols=[coefficients(lambda x:pieces(x)[j]) for j in range(6)]
    P=cols[0];common=lcm(*(v.denominator for v in P));Q=[int(t*common)for t in P]
    q=gcd(*Q);p=[z//q for z in Q]
    assert all(not f[-1] for f in cols[1:])
    assert all(enclose(f,0,R)[0]>0 for f in cols[1:4])
    assert enclose([p[1],2*p[2],3*p[3]],F(0),R)[0]>0
    assert value(p,L)<0<value(p,R)
    for _ in range(85):
        t=(L+R)/2
        if value(p,t)>0:R=t
        else:L=t
    n=L*10**21//1
    assert value(p,F(n,10**21))<0<value(p,F(n+1,10**21))
    def quot(j):
        a,b=enclose(cols[j],L,R);u,v=enclose(cols[3],L,R)
        return a/v,b/u
    X=quot(4);Y=quot(5)
    assert F('.7207')<X[0]<=X[1]<F('.7208')<F('.8734')<Y[0]<=Y[1]<F('.8735')
    # At the root, A,B,C are active. D4 is strictly on the favorable side.
    # For a negative value, a smaller denominator gives a smaller reading.
    for x,y in product(X,Y):
        assert -F(3,2)<receipts(g,x,y)[3]<-F('1.402')
    low=receipts(-g,F('.874'),F('.721'))
    assert tuple(round(v+F('.097'))for v in low)==(1,1,-2,-2)
    assert -F(3,2)-peak>-F(5,2) and -F("1.402")-L<-F(3,2)
    tab={','.join(map(str,k)):decode(k) for k in tests}
    print('coarse box',len(tests),'only possible overlap',both,'primitive',p)
    print('nm bounds x 10^18',n,n+1,'high xy',float(X[0]),float(Y[0]))
    print('low adjusted',list(map(float,[v+F('.097')for v in low])))
    Path('Sharp36.json').write_text(json.dumps(dict(polynomial=p,scaled_nm=[n,n+1],coarse=peak,
        high_x=X,high_y=Y,low_ideal=low,possible=both,lookup=tab),indent=1,default=str))
if __name__=='__main__':
    import sys
    if len(sys.argv)==4:print(decode(tuple(map(int,sys.argv[1:]))))
    else:main()
