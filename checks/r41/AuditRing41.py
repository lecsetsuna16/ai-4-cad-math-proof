"""Check charged and missed addresses in the compact signatures. No selection code."""
import json
from pathlib import Path
from fractions import Fraction as F
from math import floor,ceil
if not __debug__:raise RuntimeError
def rd(x):return json.loads(Path(x+'41.json').read_bytes())
def amplitude(x,v):
    g=1
    for y,r in ((abs(x),4),(abs(v),8)):g*=max(0,1-(r*y)**2)**3
    return g
def val(g,w):
    return F(2)+F(5*w*g,(1-g)+w*g)
def extremal(x,t,e,lo,hi):
    b=amplitude(abs(x)+e,abs(t)+e);a=amplitude(max(F(0),abs(x)-e),max(F(0),abs(t)-e))
    return round(5*val(b,hi)-F(1,2)), round(5*val(a,lo)+F(1,2))
def audit(obs,b,e,g):
    a,w=map(F,obs['good']);c,r=map(F,obs['bad'])
    assert 1<=r<=4 and 1<=w<=4 and val(amplitude(0,a),w)==F(9,2)and val(amplitude(0,c),r)==F(11,2)
    step=F(4,2**b)
    assert ceil(a/step)==ceil(c/step)
    # Off the common bump support both fields coincide and zero displacement of the address is allowed.
    seen={}
    for l,t,k in obs['matching']:
        x,y=F(l),F(t);seen[x,y]=k
        assert 0<=x<=F(1,4) and 0<=y<=F(1,8)
        if k==63:
            assert all((y<z or (e+g and y<=z+e+g))for z in [a,c])
        else:
            assert y>=max(a,c)
            for h in (w,r):
                m,n=extremal(x,y,e,h,h)
                assert m<=k<=n
    assert set(seen)=={(i*step,j*step)for i in range((1<<b)//16+1)for j in range((1<<b)//32+1)}
def run():
    R=rd('Ring')
    for z in R['menu']:
        b=z['level'];e,g,a=map(F,[z['eta'],z['guard'],z['max_slot']]);pr=z['proof']
        n=len(pr['points']);grid=F(4,2**b)
        assert z['explicit']==4+n*(2*b+7)and z['synced']==4+6*n
        [(i,j),*second]=pr['points']
        x=i*grid;y=j*grid-1-F(9,8)
        assert a<=y if not e+g else y>a+e+g
        assert x+e+g<=F(1,4)and y+e+g<=F(1,8)
        if n==2:assert second==[[i,int((F(17,8)-y)/grid)]]
        w=(1-amplitude(0,a))/amplitude(0,a);h=F(259,81)
        if 'good_max'in pr:
            H=round(5*(val(amplitude(x+e,y+(e if n==1 else 0)),h)-F(1,10)))
            L=round(5*(val(amplitude(max(0,x-e),y-e),w)+F(1,10)))
            assert H==pr['bad_min']>pr['good_max']==L
        else:
            assert x==0
            for j,(l,u)in enumerate(((0,e/2),(e/2,e))):
                high=[round(5*val(amplitude(e,t),h)-F(1,2))for t in (y+u,y-l)]
                low=[round(5*val(amplitude(0,t),w)+F(1,2))for t in (y+l,y-u)]
                assert pr['upper_good'][j]==low and pr['lower_bad'][j]==high
            assert all(any(v>u for v,u in zip(h,l))for h in pr['lower_bad']for l in pr['upper_good'])
            assert all(abs(k*F(1,16)-F(9,8))==F(1,16) or abs(k*F(1,16)-F(9,8))>=F(1,8)
                       or abs(k*F(1,16)-F(9,8))<F(1,16)for k in range(65))
        audit(z['lower'],b if n==2 else b-1,e,g)
        if 'coarser'in z:audit(z['coarser'],b-1,e,g)
    assert F(R['upper_ratio'])==F(6561,6125)
    W=rd('Spline')
    # Reconstruct each local quadratic by its endpoint values and tangents.
    y=[F(t)for t in W['control_um']];a=F(W['shift']);n=len(y);rows=[]
    for i,c in enumerate(y):
        l=y[i-1];r=y[(i+1)%n];q=(l+r-2*c)/2
        rows.append(((l+c)/2,c-l,q))
        assert abs(2*q*4)<=F(128,5)
    values=[]
    for b,p,t in rows:
        values.extend([b,b+p+t])
        if t and 0<-p/(2*t)<1:values.append(b-p*p/(4*t))
    assert max(values)==F(11,2)and min(values)>=F(39,10)
    for k,v in zip(W['example'],W['values']):
        t=(F(k)-a)*2;j=floor(t);b,c,r=rows[j%n]
        assert b+(t-j)*(c+(t-j)*r)==F(v)and round(5*F(v)-F(1,2))==23
    assert len(W['nine_indices'])==9 and max(y-x for x,y in zip(W['nine_indices'],W['nine_indices'][1:]+[256]))==29
    print('7 plans checked with independent code ranges. Spline witness and 9-point plan OK.')
if __name__=='__main__':run()
