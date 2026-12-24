"""Compute interval integrals for the leading constant and compare physical lists."""
from Fine44 import *
from math import comb
def area(n,history=True,holes=True):
    # cells of width 1/n in [0,1/2]^2. All tests are scaled integer inequalities.
    upper=lower=inside=maybe=0;D=10**12;C=n*n
    for i in range(n//2):
        for j in range(n//2):
            s=i+j;p=i*i+j*j;q=p+2*s+2
            if p*4>=C:continue
            inc=(4*q<C and p>0)
            if history:
                # active when -1+3s > p > (9s-7)/4 in unscaled variables
                if 3*(s+2)*n-C<=q or 4*p<=9*s*n-7*C:continue
                inc=inc and 3*s*n-C>p and 4*q>9*(s+2)*n-7*C
            if holes:
                x=abs(2*i+1-n//2);y=abs(2*j+1-n//2)
                if 64*((x+1)**2+(y+1)**2)<=C:continue
                inc=inc and 64*((x-1)**2+(y-1)**2)>C
            upper+=(D+C+p-1)//(C+p);maybe+=1
            if inc:lower+=D//(C+q);inside+=1
    # Kershner factor 2/(3sqrt 3), exact decimal brackets for sqrt3.
    L=1732050807568;assert L**2<3*D**2<(L+1)**2
    l=2*lower*D//(3*(L+1));h=(2*upper*D+3*L-1)//(3*L)
    return dict(n=n,old=history,holes=holes,cells=[inside,maybe],unit=D,integral=[lower,upper],constant=[l,h])
def unif():
    # Symmetric directions, equal angles, lattice rounded from a quarter-radius ring.
    return [Q.index((F(x,8),F(y,8)))for x,y in [(0,2),(1,1),(2,0),(3,1),(4,2),(3,3),(2,4),(1,3)]]
def evaluate(A,rows):
    R=[rows[i]for i in A];U=vertices(H,R)
    k,z=max((scale(z),z)for z in U if not bad(z,R))
    return dict(ids=A,top=k,corner=z)
def main():
    A=[area(n)for n in (128,512,2048)]
    A.extend([area(1024,v,h) for v,h in [(True,False),(False,True)]])
    for r in A:print('area',r)
    T=json.loads(Path('Atlas44.json').read_bytes())
    Z=R+[(128,128,-256,33)]
    K=prune(bad(z,Z)for z in vertices(H,Z)if rad(z,1,100)>0)
    S=mincover(K)
    tests=[[],unif(),T['greedy'][8][0],T['unscaled'][8][2],T['curve'][8][2],T['curve'][12][2],S]
    L=[evaluate(q,Z)for q in tests]
    for v in L:print('list',v['ids'],v['top']/D)
    O=json.loads(Path('Fine44.json').read_bytes());cost=[]
    for r in O:
        J=r['chosen']
        if J is None:continue
        n=r['n'];M=grid(n);m=len(J);bits=(n-1).bit_length()
        pay=2*bits*m;short=(len(M)-1).bit_length()*m;ctr=(comb(len(M),m)-1).bit_length()
        # Explicit audit format, fixed two-byte header n and m, then packed indices.
        asint=0
        for j in J:asint=asint*(1<<(len(M)-1).bit_length())+j
        msg=bytes([n,m])+asint.to_bytes((short+7)//8,'big')
        V=evaluate(J,list(map(row,M)))
        cost.append(dict(n=n,t=r['t'],m=m,universe=len(M),rawAddressBits=pay,indexBits=short,
                         rankBits=ctr,hex=msg.hex(),packedBytes=len(msg),maxCeil=V['top']))
    print('lists',cost)
    Path("Scale44.json").write_text(json.dumps(dict(area=A,tests=L,synthetic=S,cost=cost),indent=1))
if __name__=='__main__':main()
