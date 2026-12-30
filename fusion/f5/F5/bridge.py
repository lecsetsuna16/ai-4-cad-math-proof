"""Geometry predicates and verifiable pullback templates. Dimensions in mm."""
from atlas import *
def active_report(base,A):
    if A['status']!='certified' or base['status']['denominator']!='positive':
        return dict(status='unknown',reason='trim_or_weight')
    E=base['jumps']
    ids=[i for i,e in enumerate(E)if e.get('two_sides') and e['order']!=None]
    active=[E[i]['order']for i in ids]
    return dict(status='axis_exact',active=ids,min_order=min(active,default=None),
        cancelled=[i for i,e in enumerate(E)if e['Horder']!=None and e['order']==None],
        jump_lt3=[i for i in ids if E[i]['order']<3],oblique_lower_applicable=False)
def diamond(base,A,inp):
    # Covers the parallelogram given by the four oriented straight pcurves, independently of their speed.
    req(all(base[k][0]==0 and base[k][-1]==1 for k in ['U','V']),'normalized_diamond_required')
    loops=inp.get('loops')or[]
    req(len(loops)==1 and len(loops[0])==4 and all(r['kind']=='line' for r in loops[0]),'diamond_boundary')
    verts={tuple(map(F,r['points'][0]))for r in loops[0]}
    req(verts=={((1+w+z)/2,(1-w+z)/2)for w in (-O/2,O/2)for z in(-O/4,O/4)},'diamond_boundary')
    lines=[(k,j,c)for k,cut in enumerate((base['U'],base['V']))for j,c in enumerate(cut[1:-1],1)]
    req(all(abs(c-O/2)<O/8 for k,j,c in lines),'arc_needs_clipping')
    req(all(e['Horder']==None or e['Horder']>=3 for e in base['jumps']),'homogeneous_low_order')
    N=sum(base['degree']);w=min(c['weight'][0]for c in base['blocks'])
    mag=max(sum(abs(x)for x in v[:3]) for b in base['blocks']for v in b['H'])/w
    S=inp.get('bands',4);req(type(S)==int and 1<=S<=128,'band_budget')
    def bound(cuts):
        Y=[];Xs=set();K=0
        for a,b in zip(cuts,cuts[1:]):
            delta=(b+b*b-a-a*a)/4
            D={O/2+(2*t-1-(y*y+y-1)/4)*(1 if k==0 else -1) for k,j,t in lines for y in [a,b]}
            Xs.update(D);K+=1+len(D)
            errs=[]
            for v in range(4):
                s=Z
                for c in base['terms']:
                    i,j=c['index']
                    def e(i,t):
                        if not i:return Z
                        assert t>=3
                        return F(comb(t-1,(t-1)//2),4**t)*(delta/2)**t
                    for l,h,f in c['coeff'][v]:
                        x=e(i,l);y=e(j,h)
                        s+=abs(f)*(x+y+x*y)
                errs.append(s)
            Y.append(errs)
        E=max(sum(e[:3])for e in Y);B=max(e[-1]for e in Y)
        return dict(local=K,grid=(len(Xs)+1)*(len(cuts)-1),degree=[N,2*N],components=Y,
            lower=w-B,upper_um=1000*(E+mag*B)/(w-B) if B<w else None)
    T=[F(i,S)for i in range(S+1)]
    d=bound(T)
    sol=dict(status='F4_homogeneous_template' if d['lower']>0 else 'unknown_denominator',
        model='diamond',cuts=T,lines=lines,proof=d,control_sign='positive_unit'if all(
            all(p[-1]==1 for p in c['H'])for c in base['blocks']) else 'not_checked')
    if N<=9 and d['local']<=48 and d['lower']>0:
        from synthesis import blocks
        sol['pieces']=blocks(base,T,lines)
        sol['control_sign']='positive' if all(h[-1]>0 for z in sol['pieces']for h in z['H'])else 'unproved'
    return sol
def shear(base,A,inp,P):
    # u=x+5*x*(1-x)*y/12. The active transverse graph is rational, not polynomial.
    req(inp.get('loops') is None and base['U']==[0,O/2,1]and base['V']==[0,1],'shear_needs_one_center_knot')
    p,q=base['degree']
    req(p>=3 and base['status']['continuous']=='proved' and P[0,0][-1]==P[1,0][-1]==ONE,'shear_requires_polynomial')
    H=P[0,0];D=[change(minus(x,y),O/2,O,Z,O)for x,y in zip(P[1,0],H)]
    req(all(not c for c in D[:2])and set(D[2])=={(3,0)},'shear_needs_constant_vertical_cubic_jump')
    C=D[2][3,0];a=F(5,12);L=F(2,5);R=O/2
    g=lambda t:(O/2-t)/(a*t*(1-t))
    bands=inp.get('bands',4);req(type(bands)==int and 1<=bands<=64,'band_budget')
    T=[L+(R-L)*i/bands for i in range(bands+1)]
    U=plus(X,times(prod2(prod2(X,minus(ONE,X)),Y),a))
    M=pull(H,U,Y,ONE,p,q);r,s=2*p,p+q
    true=minus(U,times(ONE,O/2));full=times(tables(true,3)[-1],C)
    out=[]
    def send(l,h,c,d,J,err):
        if h==l or c==d:return
        H4=M[:2]+[plus(M[2],J),ONE];box=[l,h,c,d]
        out.append(dict(box=box,H=grid(H4,box,r,s),upper_um=1000*err))
    send(Z,L,Z,O,{},Z)
    B=times(prod2(X,minus(ONE,X)),a);T0=minus(times(ONE,O/2),X)
    for x0,x1 in zip(T,T[1:]):
        c,d=g(x1),g(x0)
        send(x0,x1,Z,c,{},Z)
        # Polynomial homogeneous cancellation of B^3.
        A0=times(minus(Y,times(ONE,c)),1/(d-c))
        x=prod2(A0,minus(times(B,d),T0))
        y=prod2(minus(ONE,A0),minus(T0,times(B,c)))
        J=times(prod2(prod2(x,x),minus(x,times(y,3))),C)
        send(x0,x1,c,d,J,abs(C)*((d-c)*a/4)**3/32)
        send(x0,x1,d,O,full,Z)
    send(R,O,Z,O,full,Z)
    return dict(status='rational_graph_lift',polynomial_F4=False,degree=[r,s],pieces=out,
        upper_um=max(z['upper_um']for z in out),scale=C)
def report(base,A,inp,P):
    out=active_report(base,A);mode=inp.get('registration','native')
    if mode=='native':return out
    try:
        req(out['status']=='axis_exact' and base['status']['continuous']=='proved','not_certified')
        if mode=='diamond':ret=diamond(base,A,inp)
        elif mode=='shear':ret=shear(base,A,inp,P)
        else:raise ValueError('map_not_supported')
    except ValueError as e:ret=dict(status='unknown',reason=str(e))
    return dict(native=out,requested=ret)
