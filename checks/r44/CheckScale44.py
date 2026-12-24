"""Verify support, costs and enclosure by a different set of computations."""
from CheckAtlas44 import *
def audit_area(a):
    # Bound linear pieces and squared radius over each cell. Compare integer enclosures.
    n=a['n'];D=a['unit'];l=h=0;I=O=0
    for i in range(n//2):
        for j in range(n//2):
            sq0=i*i+j*j;sq1=(i+1)**2+(j+1)**2
            bot,top=min(i,n//4),min(j,n//4)
            weak=[n*n-4*sq0,sq1]
            strong=[n*n-4*sq1,sq0]
            if a['old']:
                weak.extend([3*(i+j+2)*n-n*n-sq1,4*sq0-9*(i+j)*n+7*n*n])
                strong.extend([3*(i+j)*n-n*n-sq0,4*sq1-9*(i+j+2)*n+7*n*n])
            if a['holes']:
                dx,dy=i-n//4,j-n//4
                cx=max(abs(dx),abs(dx+1));cy=max(abs(dy),abs(dy+1))
                weak.append(cx*cx+cy*cy-(n//16)**2)
                strong.append((cx-1)**2+(cy-1)**2-(n//16)**2)
            if min(weak)<=0:continue
            O+=1;h+=-(-D//(n*n+sq0))
            if min(strong)>0:
                I+=1;l+=D//(n*n+sq1)
    assert [I,O]==a['cells']and[l,h]==a['integral']
    x,y=a['constant'];assert 27*x*x<=4*l*l and 27*y*y>=4*h*h
def check(rows,v):
    z=vec(v['corner']);t=F(v['top'],2**32)
    assert all(at(z,r)<=0 for r in H+rows)and positive(z,t-F(1,2**32))
    V={a for t0 in combinations(H+rows,3)if(a:=vertex(t0))and all(at(a,h)<=0 for h in H+rows)}
    assert V and not any(positive(x,t)for x in V)
def main():
    P=read('Scale')
    for a in P['area']:audit_area(a)
    F8=list(map(lambda q:basis(*q),menu(8)))
    u=basis(F(3,16),F(1,4));v=basis(F(5,16),F(1,4))
    T=tuple((p+q)*F(1,2)for p,q in zip(u,v))
    assert T==(F(1,2),F(1,2),-1,F(33,256))
    F8.append(T)
    for row in P['tests']:check([F8[i] for i in row['ids']],row)
    Z=H+F8
    R={x for t in combinations(Z,3)if(x:=vertex(t))and all(at(x,k)<=0 for k in H)}
    C=[sum(1<<i for i,h in enumerate(F8)if at(x,h)>0)for x in R if positive(x,F(1,100))]
    assert need(C,13) and len(P['synthetic'])==14
    for r,proof in zip(P['cost'],[k for k in read('Fine')if k['chosen']is not None],strict=True):
        b=bytes.fromhex(r['hex']);n,m=b[:2];q=menu(n);bits=(len(q)-1).bit_length()
        assert m==r['m']and n==r['n']and len(b)==r['packedBytes']
        y=int.from_bytes(b[2:],'big')
        I=[y>>((m-i-1)*bits)&(2**bits-1)for i in range(m)]
        assert I==proof['chosen']and r['t']==proof['t']
        assert r['rankBits']==(math.comb(len(q),m)-1).bit_length()
        V=vertices([q[i]for i in I],True);d=r['maxCeil']
        assert not any(positive(x,F(d,2**32))for x in V)
        assert any(positive(x,F(d-1,2**32))for x in V)
    print('five integral bounds; all list envelopes, headers and 14-row synthetic minimum verified')
if __name__=='__main__':main()
