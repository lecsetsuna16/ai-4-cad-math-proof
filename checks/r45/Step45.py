"""Cross-check field-layer disambiguation, actual XYZ before the height bit and position-only failure."""
from CheckNets45 import *
from Receiver45 import decide
from Axis45 import f32
def channels(z,scale):
    X=[(a/w,b/w,c/w,w*scale)for a,b,c,w in pts(z['net'])]
    v=list(zip(*X));D=max(max(y)-min(y)for y in v[:3])
    T=[tuple(f32((2*a-min(v[j])-max(v[j]))/D if j<3 else 2*a-1) for j,a in enumerate(r))for r in X]
    U=[T[3*i+j]if i<3 and j<3 else (-1.,)*4 for i,j in itertools.product(range(10),repeat=2)]
    C=[int(max(0,min(f32(f32(t+1)*63)/2,63)))for u in U for t in u]
    return T,C
def run():
    A=load('Nets45');g,b=A['other']['prefix'];alt=A['other']['other']
    for scale in [Q(1),Q(1,2)]:
        a,T=channels(g,scale);c,R=channels(b,scale)
        assert T==R and a!=c
    assert g['a']==b['a']and g['b']==b['b']and g['delta']==b['delta']
    assert [int((1-Q(s['c']))*16)for s in (g,b,alt)]==[12,13,13]
    assert decide(7)['field']=='Z00'and decide(7,'0')['result']=='pass'
    assert decide(7,'1')['result']=='review'and decide(6,'0')['result']=='review'
    z=A['other']['loose'];s=Q(3,50)
    for k in [g,b,alt,z]:source(k,s)
    for y in [g,b,z]:
        print('old code 35, absolute triple',code(y),'corner4',int((1-Q(y['c']))*16),'value at .3,.3',float(s2(toInt(y),(Q(3,10),)*2))**.5)
    # Two choices that individually satisfy the old message. The two cannot be spliced.
    x=Q(1,4);y=Q(1,5);c=Q(7,64)
    assert all(4<7-(4+c)/(1+2*t)<Q(19,4) for t in [x,y])
    assert 2*y*y<c
    p=Q(5,16);q=Q(1,4)
    assert keep(p,q)and 5+(2*x*(p+q)-p*p-q*q-c)/(1+x*(p+q))>Q(501,100)
    print('two keys equal, source fields unequal; split-weight fictitious combination checked')
if __name__=='__main__':run()
