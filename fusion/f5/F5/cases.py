"""Source-only mathematical fixtures. Nothing in the solver imports this file."""
from algebra import *
from copy import deepcopy
def box(p,q,U=(),V=(),w=True,region=((Z,O),(Z,O))):
    T=[[l]*(d+1)+list(c)+[h]*(d+1)for d,c,(l,h) in zip((p,q),(U,V),region)]
    a,b=[[sum(t[i+1:i+1+d])/d for i in range(len(t)-d-1)]for t,d in zip(T,(p,q))]
    M=[[[x,y,(x*y+x*x-y*y)/20,1+F((i*j+2*i+j)%5,200)if w else O]for j,y in enumerate(b)]for i,x in enumerate(a)]
    return dict(unit='mm',degree=[p,q],direction=[1,1],knots=T,domain=region,controls=M)
def ring(c,r,flip=False):
    L=[]
    for j in range(4):
        def rotate(x,y,w):
            for _ in range(j):x,y=-y,x
            return [c[0]+x*r,c[1]+y*r,w]
        L.append(dict(kind='arc',center=c,radius=r,controls=[rotate(1,0,1),rotate(1,1,1),rotate(0,1,2)]))
    if flip:
        L.reverse()
        for a in L:a['controls'].reverse()
    return L
def polygon(P):return [dict(kind='line',points=[p,q])for p,q in zip(P,P[1:]+P[:1])]
def annulus(M,offset=Z):
    c=[O/2,O/2]
    return dict(M,loops=[ring(c,3*O/8),ring([O/2+offset,O/2],O/8,True)],tau_um=5)
def hinge(t):
    M=box(3,2,[t],[],False)
    for i,row in enumerate(M['controls']):
        for h in row:h[2]=(1-t)**3 if i==4 else Z
    return M
def other_inputs():
    # Deterministic post-design cases. Arbitrary interior coefficients, not fitted templates.
    import random
    r=random.Random(32017)
    doors={}
    for k,(p,q) in enumerate([(1,4),(5,2),(2,6),(4,3),(3,5)]):
        U=[F(-2,3)]+[O/3]*(min(p,k+1))+[O*9/8]
        V=[O/5]*min(q,2)+[O*3/5]
        W=box(p,q,U,V,False,((-O,2*O),(Z,O)))
        for row in W['controls']:
            for h in row:
                h[0]+=F(r.randint(-2,2),300);h[1]+=F(r.randint(-2,2),300)
                h[2]=F(r.randint(-35,37),110);h[-1]=F(r.randint(25,55),40)
        W['direction']=[(-1)**k,(-1)**(k//2)]
        W['loops']=[polygon([(-O,0),(2,0),(2,1),(-O,1)]),ring([F(r.randint(-4,14),12),F(r.randint(3,6),10)],F(k+1,36),True)]
        doors['var'+str(k)]=W
    return doors
def main():
    A=annulus(box(2,3));B=annulus(box(3,3,[O/2],[O/2]))
    A1=dict(A,tau_um=1)
    # Piecewise NURBS and a weighted cubic in a clockwise hole.
    C=box(3,2,[O/3,O/3,2*O/3],[O/4,3*O/4])
    outer=polygon([(O/16,O/16),(15*O/16,O/16),(15*O/16,15*O/16),(9*O/16,15*O/16),
        (9*O/16,11*O/16),(7*O/16,11*O/16),(7*O/16,15*O/16),(O/16,15*O/16)])
    P=[(5*O/8,3*O/8),(5*O/8,5*O/8),(13*O/16,5*O/8),(13*O/16,3*O/8)]
    hole=polygon(P)
    hole[0]=dict(kind='nurbs',degree=2,knots=[0,0,0,'1/3',1,1,1],controls=[
        [5*O/8,3*O/8,1],[9*O/16,7*O/16,2],[11*O/16,9*O/16,1],[5*O/8,5*O/8,1]])
    hole[1]=dict(kind='bezier',controls=[[5*O/8,5*O/8,1],[5*O/8,3*O/4,2],[3*O/4,2*O/3,1],[13*O/16,5*O/8,2]])
    C.update(loops=[outer,ring([O/4,O/2],O/8,True),hole],tau_um=5)
    small=dict(box(2,3,[O/2],[],False),loops=[polygon([(0,0),(1,0),(1,1),(0,1)]),
        ring([O/4,O/2],O/2**28,True)])
    nested=box(2,2,[O/2],[],False)
    nested['loops']=[ring([3*O/8,O/2],5*O/16),ring([3*O/8,O/2],3*O/16,True),
          ring([3*O/8,O/2],O/16),ring([7*O/8,O/2],O/16)]
    tiny=O/2**36
    near=dict(box(2,2,[O/2],[],False),loops=[polygon([(0,0),(1,0),(1,1),(0,1)]),
         ring([3*O/8-tiny,O/2],O/8,True),ring([5*O/8+tiny,O/2],O/8,True)])
    cut=dict(hinge(O/2),loops=[polygon([(O/2,O/8),(O,O/8),(O,7*O/8),(O/2,7*O/8)])])
    direct=hinge(O/2)
    W=box(3,3,[O/2],[O/2],False)
    for i,row in enumerate(W['controls']):
        for j,p in enumerate(row):
            p[2]=p[0]*p[1]/20+(F(1,8) if i==4 else 0)+(F(1,8) if j==4 else 0)+(F(1,64) if i==j==4 else 0)
    W.update(registration='diamond',bands=5,loops=[polygon([(O/8,5*O/8),(5*O/8,O/8),(7*O/8,3*O/8),(3*O/8,7*O/8)])])
    # Same expression in a different homogeneous gauge across a complete break.
    cancel=box(1,1,[O/2,O/2],[],False)
    for i,row in enumerate(cancel['controls']):
        for j,h in enumerate(row):h[2]=h[0]*h[1];h[3]=1 if i<2 else 3
    jump=deepcopy(cancel)
    for row in jump['controls'][2:]:
        for p in row:p[2]+=O/10
    dead=box(3,2,[O/2],[],False)
    for row in dead['controls']:
        for t in row:t[2]=t[0]*t[1]
    deg=deepcopy(dead)
    for row in deg['controls']:
        for t in row:t[0]=t[2]=Z
    zero=box(3,1,[O/2],[],False)
    for i,row in enumerate(zero['controls']):
        for t in row:t[2]=O/8*(t[1]-O/2) if i==4 else Z
    bad=deepcopy(small);bad['loops'][0]=polygon([(0,0),(1,1),(0,1),(1,0)])
    short=deepcopy(A);short['loops'][0].pop()
    wrong=deepcopy(A);wrong['loops'][1]=ring([O/2,O/2],O/8)
    tag=deepcopy(A);tag['periodic']=[True,False]
    neg=box(2,1,[],[],False)
    for t in neg['controls'][1]:t[3]=-O/4
    nz=deepcopy(neg)
    for t in nz['controls'][1]:t[3]=-O
    unclamped=box(2,1,[],[],False)
    unclamped['knots'][0]=[-3,-1,0,1,2,4];unclamped['direction']=[-1,1]
    touch=deepcopy(near)
    touch['loops'][1:]=[ring([3*O/8,O/2],O/8,True),ring([5*O/8,O/2],O/8,True)]
    elevated=box(4,4,[],[],False)
    for row in elevated['controls']:
        for t in row:t[2]=t[0]*t[1]
    # One extra genuine knot through a vanishing leading coefficient at a crossing.
    cross=box(3,3,[O/2],[O/2],False)
    for i,row in enumerate(cross['controls']):
        for j,t in enumerate(row):
            t[2]=(O/8 if i==4 else 0)*(t[1]-O/2)+(O/8 if j==4 else 0)
    W2=dict(box(3,3,[O/2],[O/2]),registration='diamond',bands=4,loops=W['loops'])
    N=deepcopy(C);N['loops'][0][0]=dict(kind='line',points=[(O/16,O/16),(O/16+O/2**32,O/16)])
    N['loops'][0].insert(1,dict(kind='line',points=[(O/16+O/2**32,O/16),(15*O/16,O/16)]))
    micro=deepcopy(dead);micro['unit']='um'
    for row in micro['controls']:
        for t in row:
            for k in range(3):t[k]*=1000
            t[3]*=O/10**26
    off_general=annulus(box(2,3,[F(9,16)],[]))
    # A real overlapping pair of collinear edges in one otherwise closed path.
    overlap=dict(dead,loops=[polygon([(Z,Z),(O,Z),(O/2,Z),(O,O),(Z,O)])])
    grazing=dict(box(2,2),loops=[[dict(kind='bezier',controls=[[1,1,1],[-1,O/2,1],[1,0,1]]),dict(kind='line',points=[[1,0],[1,1]])]])
    return dict(**other_inputs(),grazing=grazing,off_general=off_general,overlap=overlap,tinyedge=N,micro=micro,diamondW=W2,ring=A,ring1=A1,center=B,eccentric=annulus(box(3,2),O/16),tangent=annulus(hinge(F(5,8))),
       offset=annulus(hinge(F(9,16))),complex=C,small=small,nested=nested,near=near,
       coincident=cut,shear=dict(direct,registration='shear',bands=3),diamond=W,
       cancellation=cancel,broken=jump,redundant=dead,degenerate=deg,root=zero,
       bowtie=bad,opened=short,reversed=wrong,periodic=tag,negative=neg,pole=nz,
       nonclamped=unclamped,touch=touch,coarse=dict(A,approx_depth=1),
       elevated=elevated,cross=cross)
if __name__=='__main__':
    import sys
    out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
    for name,D in main().items():dump(out/(name+'.json'),D)
