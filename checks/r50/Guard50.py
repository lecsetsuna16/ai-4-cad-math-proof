"""Reversible trim guard, area and topology controls. Ellipses only."""
from Trim50 import *
from Decode50 import contains
def pairs(P):return zip(P,P[1:]+P[:1])
def det(a,b):return a[0]*b[1]-a[1]*b[0]
def inout(g,loops,x):
    # independent of true qualification until 'undecided' is returned
    if any(det(sub(b,a),sub(x,a))<0 for a,b in pairs(g['outer'])):return 'out'
    grey=False
    for p,e in zip(loops,g['holes'],strict=True):
        if all(det(sub(b,a),sub(x,a))<0 for a,b in pairs(p)):return 'out'
        h,k,a,b=e
        if all((x[0]-h)*(y[0]-h)/a**2+(x[1]-k)*(y[1]-k)/b**2<1 for y in p):grey=True
    return 'undecided' if grey else 'in'
def inspect(g,loops,x):
    a=inout(g,loops,x)
    return 'exact_in' if a=='undecided' and contains(g,x) else 'exact_out' if a=='undecided' else a
def ring_checks(g,loops):
    areas=[]
    for P,(h,k,a,b) in zip(loops,g['holes'],strict=True):
        assert all((x-h)**2/a**2+(y-k)**2/b**2==1 for x,y in P)
        # Clockwise order is guaranteed by consecutive monotone quadrant parameters.
        assert all(det(sub(x,(h,k)),sub(y,(h,k)))<0 for x,y in pairs(P))
        A=-sum(det(x,y) for x,y in pairs(P))/2
        areas.append((a*b,A))
    def harm(n):
        x=sum(F((-1)**i,(2*i+1)*n**(2*i+1)) for i in range(34))
        return x+F(1,69*n**69)
    pi=4*(harm(2)+harm(3))
    return ceilq(sum(pi*r-A for r,A in areas),12)
def report(D):
    G=cases();trees=json.loads((D/'Trees50.json').read_bytes())
    flips={r['row']:r for r in json.loads((D/'Flips50.json').read_bytes())}
    out=[]
    for i,row in enumerate(trees):
        k=row['case'][0];g=G[k];p=polygons(g,row)
        area=ring_checks(g,p)
        extra={'T':F('8.3'),'M':F('8.2'),'R':F('12')}[k]*area
        cert=dict(row=i,UVadded=area,cut_area_mm2=ceilq(extra))
        if i in flips:
            q=v(flips[i]['uv'])
            assert inout(g,p,q)=='undecided' and inspect(g,p,q)=='exact_out'
            cert['fallback']='exact_out'
        if i==3:
            top=(F(3,10),F(511,512))
            above=(F(3,10),F(1023,1024));below=(F(3,10),top[1]-F(1,1024))
            assert inout(g,p,above)==inout(g,p,top)=='in'
            assert not contains(g,below) and inout(g,p,below)=='out'
            cert['thin']=['in','in','out']
        out.append(cert)
    return out
def quant_guard():
    # Interval over all T representatives and all tested quantization depths.
    # Euclidean poles of each active set are within a 5 mm ball diameter (checked below).
    T=read('Atlas')['T']['chart']
    D=F(0);W=F(0)
    for i in range(8):
        g=panel(T,(F(3,8),F(3,8),F(2*i+1,16)))
        P=g['points'];D=max(D,sqrtq(max(n2(sub(dehom(a),dehom(b))) for a,b in product(P,repeat=2))))
        W=max(W,max(a[-1] for a in P))
        assert min(a[-1] for a in P)>=1
    assert W<=F(13,8) and D<5
    a=F(1,2**13);b=F(1,2**15)
    dx=sqrtq(3*a*a)
    E=dx+5*b/(1-b)
    g1=[((F(13,8)+b)*(dx+E)+5*b)*S/(1-b)+b*L/(1-b)
          for S,L in [(20,F('4.065')),(10,F('2.039'))]]
    assert sqrtq(n2(g1))<F('0.03')
    return dict(max_diameter_mm=D,max_w=W,position_mm=ceilq(E),
      delta_du_mm=ceilq(g1[0]),delta_dv_mm=ceilq(g1[1]),op_mm=ceilq(sqrtq(n2(g1))))
if __name__=='__main__':
    d=HOME/'evidence'
    r=report(d)
    print(quant_guard(),[(j,float(r[j]['UVadded']),float(r[j]['cut_area_mm2'])) for j in (0,3,4,5,9,14,23)])
