"""Different audit: Gaussian three-plane intersection and open superlevel-disk containment."""
from Verify45 import *
from CheckAtlas44 import vertices,positive
def run():
    seen=0;T=read('Tables45.json');b=10**12
    for r in T:
        Z=read('Spec45.json');n,L=Z['tables'][r['table']]
        S=[(Q(x,n),Q(y,n))for x,y in L];assert all(keep(*q)for q in S)
        g,h=map(Q,(r['g'],r['h']));A=list(H)
        for u,v in S:
            # unperturbed W times summed movable mass is D minus the two fixed corner terms
            m=[1,u,v]
            if r['mode']=='local':
                m[0]-=((1-u)*(1-v))**2
                m=[x-u*u*v*v for x in m]
            A.append((2*u-h*m[1],2*v-h*m[2],-1,u*u+v*v+h*m[0]))
        V={z for t in itertools.combinations(A,3)if(z:=vertex(t))and all(at(z,l)<=0 for l in A)}
        assert V==set(pts(r['vertices']))
        assert all(at((Q(1,4),Q(1,4),Q(3,16)),l)<0 for l in A)
        a=r['upper']
        assert not any(positive(z,Q(a,b))for z in V)
        p=tuple(map(Q,r['q']));assert keep(*p)
        z=tuple(map(Q,r['limiting']));assert z in V
        x,y,c=z;u,v=p
        assert ((2-Q(a-1,b))*(x*u+y*v)-c-u*u-v*v)>Q(a-1,b)
        s=(5+Q(a,b)+h)**2+2*g*g;k=r['cap']
        assert (5+Q(k-1,b))**2<s<=(5+Q(k,b))**2
        if not h:
            # Also realize a strict rational witness at a genuine nonclosed point.
            d=Q(1)
            for j in range(144):
                d/=2;w=tuple((1-d)*t+d*r for t,r in zip(z,(Q(1,4),Q(1,4),Q(3,16))))
                if (2-Q(a-1,b))*(w[0]*u+w[1]*v)-w[2]-u*u-v*v>Q(a-1,b):
                    assert all(at(w,l)<0 for l in A);break
            else:raise RuntimeError
            print('table',r['table'],'vertex',z,'q',p,'mix 1/2^',j+1,'nominal',a)
        seen+=len(V)
    print('all',len(T),'tables, vertex checks',seen)
if __name__=='__main__':run()
