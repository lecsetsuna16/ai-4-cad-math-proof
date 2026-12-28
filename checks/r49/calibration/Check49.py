"""Standalone synthetic R49 calibration. Python 3.11+ standard library.
Run without arguments to verify. --export DIR writes only into a new directory.
No B-rep kernel or STEP importer. Offline sources must never be included in the model input.
"""
from fractions import Fraction as Q
from itertools import product
import json,sys,math
from pathlib import Path
if not __debug__:raise RuntimeError('Keep assertions enabled')
r,s=Q(1,3),Q(1,2)
def knots(k):return [0,0,0,k,1,1,1]
def N(k,t):
    K=knots(k)
    v=[Q(int(l<=t<h or t==1 and l<h==1)) for l,h in zip(K,K[1:])]
    for d in (1,2):
        v=[((t-K[i])*v[i]/(K[i+d]-K[i]) if K[i+d]!=K[i] else 0)
           + ((K[i+d+1]-t)*v[i+1]/(K[i+d+1]-K[i+1]) if K[i+d+1]!=K[i+1] else 0)
           for i in range(6-d)]
    assert sum(v)==1 and min(v)>=0
    return v
def rows(k):
    return [(Q(0),Q(0)),(k/2,Q(0)),((1+k)/2,k),(Q(1),Q(1))]
def control(a,b,ex,ey,ez):
    net=[]
    for i,(x,x2) in enumerate(rows(r)):
        for j,(y,y2) in enumerate(rows(s)):
            w=(1+a*x)*(1+b*y)
            assert w>=1
            X=x+a*x2;Y=y+b*y2
            e=int(i==j==1)
            net.append([(4000*X*(1+b*y)+e*(2+ex))/(1000*w),
                        (2000*Y*(1+a*x)+e*(Q(3,2)+ey))/(1000*w),
                        (80*X*Y+3*w+e*(Q(35,8)+ez))/(1000*w),w])
    return net
def delta(net,u,v):
    h=[(i*j)*p[3] for (i,j),p in zip(product(N(r,u),N(s,v)),net)]
    w=sum(h)
    return [1000*sum(hh*pt[t]for hh,pt in zip(h,net))/w-ref for t,ref in enumerate((4000*u,2000*v,80*u*v))]
def productF(u,v,a,b):
    return N(r,u)[1]*N(s,v)[1]/((1+a*u)*(1+b*v))
def norm2(a):return sum(q*q for q in a)
def vec(p,x,y,z):return [(2+x)*p,(Q(3,2)+y)*p,3+(Q(35,8)+z)*p]
def ellipse(u,v,ring):return ((u-ring[0])/ring[2])**2+((v-ring[1])/ring[3])**2
remote=[r,Q(3,4),Q(1,12),Q(1,10)]
center=[Q(6,25),Q(8,25),Q(11,100),Q(1,5)]
def keep(u,v,cut):
    return 0<=u<=1 and 0<=v<=1 and u+v<=Q(9,5) and ellipse(u,v,remote)>=1 and (not cut or ellipse(u,v,center)>=1)
def main():
    assert (Q(7,11)**2+Q(3,5)**2)<1
    # On either leading span verify a rational global upper bound at a=b=1/4.
    caps=[];side=[]
    for k,xx,C in [(r,[Q(17,100),Q(31,100)],Q(71,100)),(s,[Q(20,100),Q(44,100)],Q(62,100))]:
        assert (C*k*k/4-2*k)**2-4*(1+k)*C*k*k<0
        assert 2*k-2*(1+k)*xx[0]-(1+k)*xx[0]**2/4>0
        assert 2*k-2*(1+k)*xx[1]-(1+k)*xx[1]**2/4<0
        caps.append(C)
        side.append(max(N(k,t)[1]/(1+t/4) for t in xx))
    P=max(caps[0]*side[1],caps[1]*side[0])
    U2=norm2(vec(P,*[Q(1,8)]*3))
    assert P==Q(109554,269375) and U2<Q(4952,1000)**2<25
    print("Whole prefix cell with central cut: p <=",P,"maximum distance <=",math.sqrt(U2),"um")
    offline=[]
    for name,u,v,k in [('A',Q(6,25),Q(319,1000),1),('B',Q(121,500),Q(8,25),3)]:
        a=2*(r/(1+r)-u)/u**2;b=2*(s/(1+s)-v)/v**2
        x=y=z=Q(k,64)
        state=(a,b,x,y,z)
        assert [int(t*8) for t in state]==[2,2,0,0,0]
        net=control(*state)
        assert keep(u,v,False) and not keep(u,v,True)
        p=productF(u,v,a,b)
        assert p==(1+r)*(1+s)*(u/r)**2*(v/s)**2
        for ku,uv,w in [(r,u,a),(s,v,b)]:
            assert 0<uv<ku and 2*ku-(1+ku)*(2*uv+w*uv*uv)==0
        top=norm2(delta(net,u,v))
        assert top==norm2(vec(p,x,y,z))
        assert top<Q(499,100)**2 if name=='A' else top>Q(501,100)**2
        # A legal witness on B derived from the public low-resolution box, not a secret peak hint.
        probe=(Q(6,25),Q(8,25))
        if name=='B':assert keep(*probe,False) and norm2(delta(net,*probe))>25
        grid=[Q(i,12) for i in range(13)]
        for h,l in product(grid,repeat=2):
            d=delta(net,h,l)
            assert d==vec(productF(h,l,a,b),x,y,z)
            assert norm2(d)<=top
            if keep(h,l,True):assert norm2(d)<=U2
        print(name,'no central cut',str(u),str(v),float(top)**.5,'um', 'cut bound',math.sqrt(U2))
        for cut in [False,True]:
            offline.append(dict(source=name,drivers=state,poles_mm_w=net,central_cut=cut,
                 offline_only={'peak_uv':None if cut else [u,v],'max2_um2_or_upper':U2 if cut else top,
                               'proof_type':'upper' if cut else 'exact','label':'pass' if cut or top<=25 else 'reject'}))
    contract=dict(task='registered_max_euclidean_displacement',tau_um=5,equality='pass',
        units={'poles':'mm','offsets':'um','uv':'dimensionless'},degree=[2,2],knots=[knots(r),knots(s)],
        reference_mm=['4*u','2*v','0.08*u*v'],face='F1',
        topo={'outer_polygon':[[0,0],[1,0],[1,Q(4,5)],[Q(4,5),1],[0,1]],
              'hole_ellipse_cx_cy_rx_ry':remote,'candidate_hole':center,'central_cut':'unknown',
              'ring_boundary':'retained'},
        driver_order=['a','b','ex','ey','ez'],domain='[0,1) per field, independent',prefix=['010','010','000','000','000'],
        decoder={'basis':'N_i,2(u)*N_j,2(v), zero-based, i outer, j inner',
                 'weight_ij':'(1+a*U_i)*(1+b*V_j)','U_V':'Greville abscissae of u,v',
                 'surface_mm':'reference_mm + ([0,0,3] + [2+ex,1.5+ey,4.375+ez]*N_1,2(u)*N_1,2(v)/((1+a*u)*(1+b*v)))/1000'},
        operations=['read_central_cut','next_driver_bit','measure_registered_distance_at_uv'])
    if len(sys.argv)>1:
        assert sys.argv[1]=='--export'
        d=Path(sys.argv[2]);d.mkdir(exist_ok=False)
        for p,v in [('public_scheme.json',contract),('private_oracle.json',offline)]:
            (d/p).write_text(json.dumps(v,default=str,indent=2),encoding='utf8')
        # Only the input and past turns are visible. Targets and held-out oracles stay separate.
        items=[([],dict(action='read_central_cut')),
            ([dict(action='read_central_cut',value=True)],dict(action='pass',upper_um='4.952')),
            ([dict(action='read_central_cut',value=False)],dict(action='request_more_evidence'))]
        with (d/'teaching_examples.jsonl').open('w',encoding='utf8') as f:
            for history,target in items:
                f.write(json.dumps(dict(input=dict(contract=contract,history=history),target=target),default=str)+'\n')
if __name__=='__main__': main()
