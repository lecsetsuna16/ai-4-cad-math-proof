"""Independent checks of the common 3D curve and the dyadic leaf/minimality certificates."""
from AuditNet50 import *

def weights(n,u):
    return [comb(n,j)*u**j*(1-u)**(n-j) for j in range(n+1)]
def curve(P,t):
    w=weights(len(P)-1,t)
    return tuple(sum(x*y for x,y in zip(c,w)) for c in zip(*P))
def value(P,t):return eu(curve(P,t))
def restriction1(P,l,r):
    n=len(P)-1
    return geom.recover([curve(P,l+(r-l)*F(j,n)) for j in range(n+1)],n)
def proof_ratio(P):
    c=norm2(sub(eu(P[0]),eu(P[-1])))
    seq=[P]
    for _ in range(12):
        a=b=F(0)
        for Q in seq:
            Y=list(map(eu,Q))
            a+=root(norm2(sub(Y[0],Y[-1])),False,18)
            b+=sum(root(norm2(sub(x,y)),True,18) for x,y in zip(Y,Y[1:]))
        if 40000*c>=39601*b*b:return True
        if 40000*c<39601*a*a:return False
        seq=[restriction1(Q,u,u+F(1,2)) for Q in seq for u in (F(0),F(1,2))]
    raise ArithmeticError('insufficient precision')
def linear(A,B,t):return tuple((1-t)*x+t*y for x,y in zip(A,B))
def audit_seam(d,charts):
    s=get(d,'Seam');g=s['source']
    C=list(map(v,g['edge']));L=list(map(v,g['pcA']));R=list(map(v,g['pcB']))
    for P in (C,L,R):assert min(x[-1] for x in P)>0
    assert len(C)==len(L)==4 and len(R)==5
    knots=v(g['knots_t']);assert knots==(0,F(1,2),F(2,3),1)
    assert 'E-' in g['loops']['A'] and 'E+' in g['loops']['B']
    # Check affine p-curves/formulas after clearing their known positive denominators.
    # Homogeneous compositions per span and C after one cross-multiplication
    # have degree <= (3+1)*4+3=19. 20 distinct nodes are sufficient.
    for l,r in zip(knots,knots[1:]):
        for i in range(20):
            t=l+(r-l)*F(i,19);x,y=value(L,t);u,w=value(R,t)
            assert x==t and u*(2-t)==t and y==w
            assert (y-F(1,2))*(4+2*t)==t*(1-t)*(1+2*t)
            z=value(C,t)
            for a,q in [('A',(x,y)),('B',(u,w))]:
                p=charts[a];h=geom.eval4(p,p['points'],q)
                assert h[3]>0 and eu(h)==z
                # V interpolation is affine in Euclidean space.
                assert all(m[-1]==n[-1] for m,n in zip(p['points'][::2],p['points'][1::2]))
    e=s['independent'];t=F(e['t']);u=F(e['r'])
    a=linear(value(L,F(0)),value(L,F(1,2)),2*t)
    b=linear(value(R,F(0)),value(R,F(1,2)),3*u)
    for k,x,q in [('A',a,'a'),('B',b,'b')]:
        h=charts[k];assert eu(geom.eval4(h,h['points'],x))==v(e[q])
    assert norm2(sub(v(e['a']),v(e['b'])))*10**6==F(e['norm2_um'])==F(3341,49)
    for row in s['plans']:
        goal=F(row['tol']) if row['tol'] else None
        T=(goal/1000)**2 if goal else None
        splits={(F(l),F(r)):F(t) for l,r,t in row['must_split']}
        leaves={(F(l),F(r)):(depth,F(b),F(k)) for l,r,depth,b,k in row['leaves']}
        queue=[]
        def error(l,r,x):
            q=curve(C,l+(r-l)*x);m=linear(value(C,l),value(C,r),x)
            return tuple(a-q[3]*b for a,b in zip(q,m))+(q[3],)
        def verify(it,l,r):
            branch=int(next(it))
            if not T:
                ok=all(proof_ratio(restriction1(P,l,r)) for P in (L,R))
                assert ok==(not branch)
            if branch:
                if T:assert norm2(eu(error(l,r,(splits[l,r]-l)/(r-l))))>T
                m=(l+r)/2
                verify(it,l,m);verify(it,m,r);return
            queue.append([l,value(C,l)])
            j,b,k=leaves[l,r]
            assert norm2(eu(error(l,r,F(1,2))))==k
            for i in range(1<<j):
                H=geom.recover([error(l,r,F(4*i+a,4<<j)) for a in range(5)],4)
                assert min(z[-1] for z in H)>0 and max(norm2(eu(z)) for z in H)<=b
            assert (not T or b<=T) and b*10**6<=F(row['upper_um'])**2
        for l,r,t in zip(knots,knots[1:],row['trees']):
            obj=iter(t);verify(obj,l,r);assert next(obj,None) is None
        assert len(queue)==len(leaves)==row['count']
        assert max(h[2] for h in leaves.values())*10**6>=F(row['lower_um'])**2
        queue.append([F(1),value(C,F(1))])
        assert len(wire(queue))==row['bytes_polyline']
    print('PASS: shared seam (3 intervals, 20 exact tests each), mismatch and all dyadic descendants.',flush=True)

def circle_test():
    # pi/4 = atan(1/2)+atan(1/3), independent of the supplied Machin interval.
    def a(n):
        l=sum(F((-1)**i,(2*i+1)*n**(2*i+1)) for i in range(36))
        return l,l+F(1,73*n**73)
    lo,hi=[4*(u+w) for u,w in zip(a(2),a(3))]
    # independent angle-halving radical cos(9 degrees)
    def cr(up):return root((1+root(10+2*root(F(5),up,25),up,25)/4)/2,up,25)
    L,U=cr(False),cr(True)
    assert F('12.3116594')<1000*(1-U)<=1000*(1-L)<F('12.3116595')
    assert U<F('0.994')
    assert F('0.9958927352')<root(1-U*U,False,23)*20/hi
    assert root(1-L*L,True,23)*20/lo<F('0.9958927353')
    def height(n):
        def c(t,m):
            z=F(1);s=z
            for j in range(1,m+1):
                z*=-t*t/((2*j)*(2*j-1));s+=z
            return s
        return 1000*(1-c(lo/n,12)),1000*(1-c(hi/n,11))
    count=[]
    for target in [F(5),F(1),F(1,5)]:
        for debt in [F(0),F('0.196632')]:
            from math import pi,acos,ceil
            n=ceil(pi/acos(1-float(target-debt)/1000))
            assert height(n-1)[0]+debt>target>=height(n)[1]+debt
            count.append(n)
    print('PASS: radical and independent alternating series for circle. Counts with/without allowance:',count)
    return count
if __name__=='__main__':
    d=ROOT/'evidence'
    circle_test()
    audit_seam(d,{k:readpanel(get(d,'Seam')['source'][k]) for k in ('A','B')})
