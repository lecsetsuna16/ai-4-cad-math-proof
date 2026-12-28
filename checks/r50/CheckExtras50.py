"""Independent checks for area, the narrow gap, the two negative controls, and finite costs."""
from Audit50 import *
def check(d):
    G={k:readpanel(a) for k,a in get(d,'Panels').items()}
    result=get(d,'Guard')
    for i,r in enumerate(get(d,'Trees')):
        g=G[r['case'][0]];E=g['holes'];A=F(0);w=result['loops'][i]
        for j,t in enumerate(r['trees']):
            h=E[j//4];x,y=h[:2]
            for a,b,bit in parse(t):
                if bit:continue
                u,vv=epoint(h,j%4,a);p,q=epoint(h,j%4,b)
                A+=((vv-y)*(p-x)-(u-x)*(q-y))/2
        # pi upper, replayed by second alternating-series identity.
        def atan(n):return sum(F((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(38))
        pi=16*(atan(5)+F(1,77*5**77))-4*atan(239)
        area=pi*sum(p*q for x,y,p,q in E)-A
        assert 0<area<=F(w['UVadded'])
        assert area*dict(T=F('8.3'),M=F('8.2'),R=12)[r['case'][0]]<=F(w['cut_area_mm2'])
    assert G['T']['holes'][2][1]+G['T']['holes'][2][3]==F(511,512)
    # The 101-strip example uses the same untrimmed mask and a degree-4 tensor bubble.
    loss=get(d,'Algebra')['loss'];a=loss['omitted'];u,y=v(loss['witness'])
    assert len(set(loss['chosen']))==100 and a not in {i//2 for i in loss['chosen']}
    K=tuple([F(0)]*5+sum(([F(j,101)]*4 for j in range(1,101)),[])+[F(1)]*5)
    assert dict(geom.values(K,4,u))[4*a+2]*comb(4,2)*y*y*(1-y)**2*F(loss['height_um'])==6
    assert loss['local_ctrl_index']==[4*a+2,2]
    for j in loss['chosen']:
        t=j//2
        assert max(K[4*a+2],F(t,101))>=min(K[4*a+7],F(t+1,101))
    def expr(k):
        g=G[k];A=g['points'];P=[eu(p) for p in A]
        return root(max(norm2(sub(a,b)) for a in P for b in P))
    assert expr('T')<5
    # orientation-preserving perturbation under the specified position and weight roundings
    T=rd('Atlas')['T']['chart']
    for j in range(8):
        Z=original(T,(F(3,8),F(3,8),F(2*j+1,16)))
        A=list(map(eu,Z))
        assert all(1<=a[3]<=F(13,8) for a in Z) and max(norm2(sub(a,b)) for a in A for b in A)<25
    e=root(F(3,2**26));b=F(1,2**15);v0=e+5*b/(1-b)
    err=[(S*((F(13,8)+b)*(e+v0)+5*b)+b*L)/(1-b)
      for S,L in [(20,F(4065,1000)),(10,F(2039,1000))]]
    assert norm2(err)<=F(result['rounding']['op_mm'])**2<F(3,100)**2
    # old price certificate remains valid for 8 cells as well as their common trim options
    tiled=get(d,'Tiles')['tiled']
    assert max(F(y[1]) for x in tiled for y in x)==F('0.166526016')
    for t in get(d,'Rounding')['T4']:
        b=t['xyz_bits'];assert t['snapshot_B']==(30*(3*(b+4)+b+3)+7)//8
        assert (t['status']=='proved')==(F('0.166526016')+F(t['radius'])<=F(1,5))
    print('PASS: area, rounding stability, 101 strips, and refined family radius.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evidence')
