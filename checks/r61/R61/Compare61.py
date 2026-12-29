"""Check spectral formulas, old synthetic measurements and the smaller norming menu."""
from Verify61 import matrix,root,load,b,dot,F,c,comb
from math import factorial as fact
from itertools import product
import struct
def elev(q,n):
    return [[F(c(q,j)*c(n-q,i-j),comb(n,i)) for j in range(q+1)] for i in range(n+1)]
def mv(A,v):return [dot(x,v) for x in A]
def lam(n,i):return F(fact(n)**2,fact(n+i+1)*fact(n-i))
def check(p,q):
    n=p+q;E=elev(q,n)
    eig=[lam(q,j)/lam(n,j) for j in range(q+1)]
    for j in range(q+1):
        z=mv(elev(j,q),[(-1)**(j-i)*comb(j,i) for i in range(j+1)])
        assert any(z)
        assert mv(zip(*E),mv(E,z))==[x*eig[j] for x in z]
    ans=F(fact(p))
    for i in range(1,p+1):ans*=F(2*q+i+1,(q+i)**2)
    assert ans==eig[-1]==min(eig) and all(a>b0 for a,b0 in zip(eig,eig[1:]))
    # Two populations of q+p slots with k marked items. Centered moment recursion.
    for k,y in enumerate(mv(E,z)):
        t=F(k,n);a=1-2*t;M=[1,0]
        for l in range(2,p+1):M.append(-F(l-1,n-l+1)*(a*M[-1]+t*(1-t)*M[-2]))
        g=sum(comb(p,i)*comb(p-i,j)*(-1)**(i+j)*M[i]*M[j]*a**(p-i-j)
              for i in range(p+1) for j in range(p+1-i))
        assert y==(-1)**(q+k)*comb(n,k)*g
    return ans
def regress():
    T=load('base/examples');J=load('base/map')['selection']
    D,h=matrix(3,3)
    ids=[i*7+j for i in range(7) for j in range(7-i)]
    ids+=[48-i for i in ids]
    tris={}
    for row in T:
        H=list(map(F,row['x']))
        assert H==[H[0]+2*(i==6) for i in range(16)]
        Y=[dot(D[ids[i]],H)/h for i in J]
        for r,M,w in [('triangle',Y,12),('mother',H,16)]:
            assert all(0<=v<8 for v in M)
            assert sum(int(y*(2**w)/8)<<((len(M)-i-1)*w) for i,y in enumerate(M))==int(row[r],16)
        tris.setdefault(row['triangle'],[]).append(H[0]+F(32,81))
    assert len(T)==11 and len(tris)==9 and [F('4.9998'),F(5),F('5.0002')] in tris.values()
    print('57: 11 wires; 9 distinct triangle packets; 4.9998,5,5.0002 collide')
    D,h=matrix(2,2);S=load('base/fan')['S'];P=load('base/packets');H=load('base/lower')['cuts']
    assert len(P)==21
    for j,z in enumerate(P):
        f=list(map(F,z['control']))
        assert len(f)==9 and min(f)>=4 and max(f)<=6
        w=struct.unpack('>20H',bytes.fromhex(z['wire']))
        assert max(w)<=44000 and all(abs(F(x+78000,20000)-dot(D[i],f)/h)<=F(1,10) for x,i in zip(w,S))
        if j==0:assert max(f)<=F('4.89995') and z['action'][0]=='pass'
        else:
            i,k,m,_=H[j-1]
            assert dot(f,b(2,2,F(i,m),F(k,m)))>=F('5.10005') and z['action'][0]=='reject'
    # Reconstruct the entire old tree as a function, evaluate both independent real positions.
    z=P[4];x,y=map(F,z['action'][3]);assert (x,y)==(F(5,8),F(7,8))
    H4=list(map(F,z['control']));h0=dot(b(2,2,x,y),H4);h1=dot(b(2,2,F(0),F(3,4)),H4)
    assert h0==F(3197093,640000) and h1==F(102749,20000)
    def path(T,r):
        if 'cut'in r:
            i,j=r['cut'];m=tuple((p+q)/2 for p,q in zip(T[i],T[j]))
            for k,s in zip([i,j],r['children']):
                U=T[:];U[k]=m;yield from path(U,s)
        else:yield T,r['proof']
    def area(p,q,r):return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    answers=dict(zip(S,[F(v+78000,20000) for v in struct.unpack('>20H',bytes.fromhex(z['wire']))]))
    modes=[(i,j,4-i-j) for i in range(5) for j in range(5-i)]
    hits=[]
    for j,g in enumerate(load('base/fan')['G']):
        u=F(j)
        for T,W in path([(u,u),(1-u,u),(u,1-u)],g):
            K=[area((x,y),T[(i+1)%3],T[(i+2)%3])/area(*T) for i in range(3)]
            if min(K)<0:continue
            assert sum(K)==1
            a=sum(comb(4,i)*comb(4-i,j)*K[0]**i*K[1]**j*K[2]**k*sum(answers[t]*F(r) for t,r in l) for (i,j,k),l in zip(modes,W))
            hits.append(a)
    assert max(hits)>5
    print('60: true at trigger',h0,'decoder',hits,'other true point',h1)
    bound=6*(1-(F(22,7)*F(7,80))**2/2)*(1-(F(22,7)*F(5,56))**2/2)-F(2340,65536)
    assert bound>F('5.51012')
    print('mesh',18*41*29,bound,float(bound))
if __name__=='__main__':
    assert __debug__
    regress()
    for p,q in product(range(1,7),range(1,17)):check(p,q)
    print('96 spectral tests. squared minimum singular value, q=5 p=7:',check(7,5))
