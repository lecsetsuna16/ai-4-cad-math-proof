"""Continuum lower audit: exact closed-disk intersections and 6-way cover exclusion.
The proof over-relaxes to every point of the plane, including trimmed holes."""
from CheckAtlas44 import *
def nonneg(e,f,d):
    if e>=0:return f>=0 or e*e>=f*f*d
    return f>0 and e*e<=f*f*d
def masks(V):
    L=math.lcm(*(d for a,b,c,d in V))
    P=[(a*(L//d),b*(L//d),c*(L//d)*L)for a,b,c,d in V]
    R=[a*a+b*b-c for a,b,c in P];assert min(R)>0
    for i,j in combinations(range(6),2):
        x,y,_=P[i];u,v,_=P[j];s=(x-u)**2+(y-v)**2
        b=s-R[i]-R[j];assert b>0 and b*b>4*R[i]*R[j]
    W=set()
    def save(m):
        if m&63:
            assert (m&63).bit_count()==1
            W.add(m)
    for i,(x,y,c) in enumerate(P):
        save(sum(1<<k for k,(p,q,d)in enumerate(P)if 2*(p*x+q*y)-d>=x*x+y*y))
        for j in range(i):
            a,b,g=P[j];dx=a-x;dy=b-y;s=dx*dx+dy*dy
            h=g-c-2*(dx*x+dy*y);D=4*s*R[i]-h*h
            if s==0 or D<0:continue
            # On circle i, comparison for every other circle is affine in (U,V).
            l=r=0
            for k,(p,q,d)in enumerate(P):
                f=p-x;e=q-y
                A=s*(2*(f*x+e*y)-d+c)+h*(f*dx+e*dy)
                B=e*dx-f*dy
                if nonneg(A,B,D):l|=1<<k
                if nonneg(A,-B,D):r|=1<<k
            assert l>>i&1 and r>>i&1 and l>>j&1 and r>>j&1
            save(l);save(r)
    return W
def impossible(W,U,verbose=True):
    L=[]
    for x in sorted({u&U for u in W},key=lambda z:(-z.bit_count(),z)):
        if not any(not x&~y for y in L):L.append(x)
    P=[sum(1<<j for j,m in enumerate(L)if m>>i&1)for i in range(U.bit_length())]
    groups=[P[i]for i in range(6)]
    def fail(unused,left):
        if not left:return False
        Z=min((P[i]&unused for i in elements(left)),key=int.bit_count)
        for k in elements(Z):
            g=(L[k]&63).bit_length()-1
            if not fail(unused&~groups[g],left&~L[k]):return False
        return True
    if verbose:print('mask count',len(W),'maximal',len(L),'groups',[x.bit_count()for x in groups])
    return fail((1<<len(L))-1,U)
def audit():
    T=read('Free');Q=[tuple(map(F,v))for v in T['upper']]
    assert len(Q)==7 and all(above(*q) and all(0<=v<=1 for v in q)for q in Q)
    S=vertices(Q,True);L=T['ceil']
    assert L*100<=2**32 and S and not any(positive(z,F(L,2**32))for z in S)
    assert any(positive(z,F(L-1,2**32))for z in S)
    V=T['lower']
    for Z in V:
        z=vec(Z);assert all(at(z,h)<=0 for h in H) and all(at(z,H[i])<0 for i in [1,3,4,6,7]) and positive(z,F(1,100))
    W=masks(V)
    assert impossible(W,2**len(V)-1)
    print('PASS continuous t=0.01, exact minimum 7. upper vertices',len(S),'lower sources',len(V))
if __name__=='__main__':audit()
