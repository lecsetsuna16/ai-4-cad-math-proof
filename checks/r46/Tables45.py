"""Reference seven-site envelopes. Project away c, clip lower faces in (a,b)."""
from fractions import Fraction as Q
from itertools import product
from math import isqrt
import json
from pathlib import Path
data=json.loads(Path("Spec45.json").read_bytes())
def menu(k):
    n,P=data['tables'][k];return [tuple(Q(i,n)for i in p)for p in P]
def keep(u,v):
    return 0<=u<=1 and 0<=v<=1 and all((u-Q(x))**2+(v-Q(y))**2>=Q(r)**2 for x,y,r in data['holes'])
def val(p,x):return sum(a*b for a,b in zip(p,(*x,1)))
def trim(P,B):
    out=[]
    for a,b in zip(P,P[1:]+P[:1]):
        r,s=val(B,a),val(B,b)
        if r>=0:out.append(a)
        if r*s<0:out.append(tuple((r*v-s*u)/(r-s)for u,v in zip(a,b)))
    return out
def sub(a,b):return tuple(i-j for i,j in zip(a,b))
def envelope(S,h=Q(0),local=False):
    L=[(0,0,Q(0)),(Q(9,4),Q(9,4),-Q(7,4))]
    U=[(0,0,Q(1,4)),(3,3,-1)]
    for u,v in S:
        assert keep(u,v)
        k=(u*v)**2 if local else 0
        r=((1-u)*(1-v))**2 if local else 0
        L.append(((2-h)*u+h*k,(2-h)*v+h*k,-u*u-v*v-h*(1-k-r)))
    x0=(Q(1,4),Q(1,4));H=Q(1,2)
    assert all(val(l,x0)<Q(3,16)for l in L) and min(val(m,x0)for m in U)>Q(3,16)
    for A,B,s in [(L,U,1),(U,L,-1)]:
        for f in A:
            P=[(Q(0),Q(0)),(H,Q(0)),(H,H),(Q(0),H)]
            for g in A:P=trim(P,tuple(s*y for y in sub(f,g)))
            for g in B:P=trim(P,tuple(s*y for y in sub(g,f)))
            for p in P:yield (*p,val(f,p))
def exceed(x,t):
    a,b,c=x;p=(1-t/2)*a;q=(1-t/2)*b
    # Concave quadratic on the retained parameter set.
    if keep(p,q):return p*p+q*q-c>t
    assert (p-Q(1,4))**2+(q-Q(1,4))**2<Q(1,256)
    # Max on rim at o+R*n with n parallel to (p,q)-o
    k=(p+q)/2-Q(33,256)-c-t
    return k>0 or k*k<((p-Q(1,4))**2+(q-Q(1,4))**2)/64
def point(x,t):
    a,b,c=x;p=(1-t/2)*a;q=(1-t/2)*b
    if keep(p,q):return p,q
    A=p-Q(1,4);B=q-Q(1,4);k=A*A+B*B
    l=Q(isqrt((k.numerator<<160)//k.denominator),2**80)
    r=B/(l+abs(A))if l else Q(0)
    return Q(1,4)+(1 if A>=0 else -1)*(1-r*r)/(16*(1+r*r)),Q(1,4)+r/(8*(1+r*r))
def bracket(V):
    L=0;U=10**12
    while U-L>1:
        m=(U+L)//2
        if any(exceed(v,Q(m,10**12))for v in V):L=m
        else:U=m
    z=next(x for x in sorted(V) if exceed(x,Q(L,10**12)))
    t=Q(L,10**12);p=point(z,t);u,v=p;a,b,c=z
    assert keep(u,v)and (2-t)*(a*u+b*v)-u*u-v*v-c>t
    return U,z,p
def bound(U,g,h):
    s=((5+Q(U,10**12)+h)**2+2*g*g)*10**24
    k=isqrt(s.numerator//s.denominator)
    return k+int(k*k<s)-5*10**12
def run():
    R=[]
    for k in data['tables']:
        S=menu(k)
        for mode,h,g in [('nominal',Q(0),Q(0)),('uniform',Q(1,4096),Q(1,32)),('local',Q(1,4096),Q(1,32)),
                         ('uniform',Q(1,256),Q(1,256)),('local',Q(1,256),Q(1,256)),
                         ('uniform',Q(1,32),Q(1,32)),('local',Q(1,32),Q(1,32))]:
            V=sorted(set(envelope(S,h,mode=='local')))
            y,z,p=bracket(V);b=bound(y,g,h)
            R.append(dict(table=k,mode=mode,h=h,g=g,vertices=V,upper=y,limiting=z,q=p,cap=b))
            print(k,mode,h,len(V),y,b,z if not h else '')
    Path('Tables45.json').write_text(json.dumps(R,default=str,indent=1))
if __name__=='__main__':run()
