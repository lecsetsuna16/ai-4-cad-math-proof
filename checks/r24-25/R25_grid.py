"""New small test families; no R24 source histories, no imports from a CAD package.
Rational arithmetic for all decisions. Python 3.11+. Coordinates and errors in nm.
"""
from fractions import Fraction as F
from math import gcd,ceil,isqrt
from pathlib import Path
import json
if not __debug__:raise RuntimeError("enable assertions")
N=2**16
gamma=F(1,10**7)
c=F(5,2)
lo,hi=F(5,8),F(5,6)
A,Q=5741,13860
assert gcd(A,Q)==1 and 0<A<Q and Q<=N//4
alpha=F(A,Q)
def power_model(d):
    # ceil(N*(8/N)**(1/d)) without taking floating roots
    l,r=0,N
    while l+1<r:
        j=(l+r)//2
        if j**d>=8*N**(d-1):r=j
        else:l=j
    J=r
    assert 1<J<N and (J-1)**d<8*N**(d-1)<=J**d
    def f(i,j):return (8*F(i,N)+F(j,N)**d)/9
    ep=max(F(1,9*N**d),F(J**d-(J-1)**d,18*N**d))
    def pos(t):
        i=(9*N*t)//8
        l,r=0,J
        while l+1<r:
            j=(l+r)//2
            if f(i,j)<t:l=j
            else:r=j
        return i,min([max(1,l),r],key=lambda j:abs(f(i,j)-t))
    return f,ep,pos
def oblique():
    assert (1+alpha)*lo-3*alpha/4>F(1,100)
    assert (1+alpha)*hi-alpha/2<1-F(1,100)
    # A complete period gives all Q residue classes once.
    offset={A*j%Q:j for j in range(N//2,N//2+Q)}
    assert len(offset)==Q
    def pos(t):
        z=round(t*(A+Q)*N)
        j=offset[z%Q]
        i=(z-A*j)//Q
        return i,j
    return lambda i,j:F(Q*i+A*j,(Q+A)*N),F(1,2*(A+Q)*N),pos
def check_geometry(name,f):
    # Residual interpolation on actual non-coplanar 2-triangle mesh and bilinear
    # Bezier patch: (x,0,y)*f. For the sixth-degree test use tensor Bernstein.
    from math import comb
    for i,j in [(3,N-7),(N//2,265),(N-25,N-1),(1211,1211),(N,N)]:
        u,v=F(i,N),F(j,N)
        if name=='oblique' or name=='axis':
            values=[f(0,0),f(N,0),f(0,N),f(N,N)]
            tri=[1-max(u,v),max(0,u-v),max(0,v-u),min(u,v)]
            bil=[(1-u)*(1-v),u*(1-v),(1-u)*v,u*v]
            assert sum(t*x for t,x in zip(tri,values))==sum(t*x for t,x in zip(bil,values))==f(i,j)
            assert 10*tri[-1]==10*min(u,v) and 10*bil[-1]==10*u*v
        else:
            d=int(name[3:])
            assert sum(F(8*a+(b==d),9)*(u if a else 1-u)*comb(d,b)*v**b*(1-v)**(d-b)
                       for a in (0,1)for b in range(d+1))==f(i,j)
def possible(f,eps,pos,b,name):
    check_geometry(name,f)
    # 2.5 is assigned to 2 by round-to-even; a response >= 3 gives f > 2.5/x.
    D=F(32,5)*((hi-lo)/2**b+2*eps)
    probes=[]
    tests=[F(3)+F(i,40)for i in range(41)]+[F(7,2),F(3),F(4),F(18,5)]
    for x in tests:
        l,h=lo,hi
        for _ in range(b):
            mid=(l+h)/2
            i,j=pos(mid);z=f(i,j)
            assert 0<i<N and 0<j<N and abs(z-mid)<=eps
            y=round(x*z)
            assert (y>=3)==(z>c/x)
            if y>=3:h=min(h,z)
            else:l=max(l,z)
            assert l<=c/x<=h
        assert c/l-c/h<=D
        probes.append(h-l)
    ans=dict(family=name,uv_bits=16,b=b,eps=str(eps),eps_display=float(eps),
             diameter_squared=str(2*D*D),diameter_display=float(2*D*D)**.5,
             sufficient_by_this_bound=bool(2*D*D<gamma*gamma),test_count=len(tests))
    print(name,'address radius',float(eps),'E diameter <=',ans['diameter_display'],'sufficient?',ans['sufficient_by_this_bound'])
    return ans
def witness():
    # Explicit all-address collision on f=u, also on the 2D grid.
    x0=F(33,10); x1=x0+4*gamma
    # Choose a rational y slightly below sqrt((5-gamma)^2-x0^2)
    y=F(isqrt(int(((5-gamma)**2-x0**2)*10**26)),10**13)
    assert 3<=y<=4 and x0**2+y**2<=(5-gamma)**2 and x1**2+y**2>(5+gamma)**2
    pairs=[(round(x0*F(i,N)),round(x1*F(i,N)))for i in range(N+1)]
    assert all(x==z for x,z in pairs)
    print('axis collision, 65537 equal X codes, every v',x0,x1,y)
    return list(map(str,(x0,x1,y)))
def main():
    out={'same_16bit_codes':witness(),'bounds':[]}
    opts={'axis':(lambda i,j:F(i,N), F(1,2*N),lambda t:(round(t*N),N//2)),
          'oblique':oblique(),'pow2':power_model(2),'pow6':power_model(6)}
    for name,v in opts.items():out['bounds'].append(possible(*v,26,name))
    # Algebraic slope sqrt(2)-1, convergent A/Q. The closest rational-slope
    # grid point has an additional deterministic O(1/Q^2) error if just reused.
    # For O(1/(QN)), choose the residue for the *true* target after subtracting j0.
    assert abs((A+Q)**2-2*Q*Q)==1
    # 1.5/(sqrt(2) Q N) for the irrational family, conservative sqrt(2)>1.4.
    e=F(15,14*Q*N)
    assert 2*(F(32,5)*((hi-lo)/2**26+2*e))**2 < gamma**2
    out['algebraic_theoretical_eps_le']=str(e)
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':main()
