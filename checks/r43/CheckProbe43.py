"""No point selection. Reconstruct the cut polytope from scratch, validate upper covers.
Replay one measurement using the two nets with the same ten purchased bits."""
from CheckVector43 import visit,A,basis,read,F,product
import json
from pathlib import Path
if not __debug__:raise RuntimeError
def run():
    z=read('Probe')
    assert z['attempts'][-1]['b']==1 and z['attempts'][-1]['index']==[1,1]
    assert set(map(F,z['coeff']))=={F(9,64)}
    A0=[F(0)]*2+[F(-2)]*2;H=[F(31,5)]*2+[F(22,5)]*2
    V=set()
    for i in range(4):
        for sides in product(range(2),repeat=3):
            a=[(A0[j],H[j])[s]for j,s in zip([k for k in range(4)if k!=i],sides)]
            for val in (A0[i],H[i],F(64,5)-sum(a)):
                p=tuple(a[:i]+[val]+a[i:])
                if A0[i]<=val<=H[i]and sum(p)<=F(64,5):V.add(p)
    W={tuple(map(F,a)):r for a,r in z['proofs']};assert set(W)==V
    assert all(r['state']=='below'for r in W.values())
    h=sum(visit(a,F(11,2),t,True)for a,t in W.items())
    assert round(F(47,10)*5)==24 and round(F(46,10)*5)==23
    # Avoid any sqrt rounding: show the nominal values are strictly inside their two output cells.
    out=[]
    for y in read('Traces')['matched']:
        w=F(y['w']);q=list(map(F,y['coefficients']))
        x0=F(1,2)
        b,c,d=A(q,w,basis(x0),basis(x0));v=(b*b+c*c)/d**2
        code=next(k for k in range(1,63) if F(2*k-1,10)**2<v<F(2*k+1,10)**2)
        out.append(code)
    assert out[0]<=23<out[1]
    print(len(V),'vertices',h,'rows; center codes',out)
if __name__=='__main__':run()
