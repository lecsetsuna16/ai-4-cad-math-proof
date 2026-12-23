"""Cross-check interval certificates using positive dependencies of at most
three plane normals, not Fourier--Motzkin. Exact algebraic cell sampling.
Only Check34 supplies input parsing, shape reconstruction and even rounding."""
from Check34 import read,menu,even,half,R,Path,product,combinations,json
from functools import lru_cache
from math import gcd,lcm,isqrt
import gzip,sys
Z=R(0);O=R(1)
def det(a,b):return a[0]*b[1]-a[1]*b[0]
def circuits(A):
    for i,j in combinations(range(len(A)),2):
        x,y=A[i],A[j]
        if not det(x,y) and sum(a*b for a,b in zip(x,y))<0:
            yield ((i,abs(y[0] or y[1])),(j,abs(x[0] or x[1])))
    for i,j,k in combinations(range(len(A)),3):
        x,y,z=A[i],A[j],A[k]
        l,m,n=det(y,z),det(z,x),det(x,y)
        if l*m>0 and n*m>0:yield ((i,abs(l)),(j,abs(m)),(k,abs(n)))
def primitive(v):
    m=lcm(*(t.denominator for t in v));a,b,c=(int(t*m) for t in v)
    h=gcd(a,b,c) or 1
    return a//h,b//h,c//h
@lru_cache(None)
def zeroes(t):
    a,b,c=t
    if not a:return (R(-c,b),) if b else ()
    if a<0:return zeroes((-a,-b,-c))
    D=b*b-4*a*c
    if D<0:return ()
    q=isqrt(D)
    if q*q==D:return (R(-b-q,2*a),R(-b+q,2*a))
    return ((a,b,c,-1),(a,b,c,1))
@lru_cache(None)
def bracket(x,m):
    if isinstance(x,R):return (x,x)
    a,b,c,s=x;d=isqrt((b*b-4*a*c)*m*m)
    n=-b*m+s*d
    return min(R(n,2*a*m),R(n+s,2*a*m)),max(R(n,2*a*m),R(n+s,2*a*m))
def accepts(g,real,near):
    for (a,b,c),strict in g:
        if real in zeroes((a,b,c)):v=0
        else:v=(a*near+b)*near+c
        if v<0 or strict and not v:return False
    return True
def show(x):return str(x) if isinstance(x,R) else 'r(%d,%d,%d,%d)'%x
def sides(k,S):
    # Test every boundary separately. At an irrational root, any other
    # polynomial has the sign of its neighbour unless it vanishes there.
    events={Z,O}
    for t,_ in S: events.update(zeroes(t))
    m=1000
    while True:
        Q=sorted(events,key=lambda x:bracket(x,m)[0])
        if all(bracket(x,m)[1]<bracket(y,m)[0] for x,y in zip(Q,Q[1:])):break
        m*=1000
    Q=Q[Q.index(Z):Q.index(O)+1]
    P=[];start=None;last=None
    for i,t in enumerate(Q):
        if i==0:r=Z
        else:r=(bracket(Q[i-1],m)[1]+bracket(t,m)[0])/2
        for l,u,b,point in ([] if i==0 else [(Q[i-1],t,False,r)])+[(t,t,True,t)]:
            if accepts(S,point,r):
                if start is None:start=('['if b else '(')+show(l)
                last=show(u)+(']'if b else ')')
            elif start!=None:
                P.append(start+','+last);start=None
    if start!=None:P.append(start+','+last)
    return P
def audit(d,pts,T):
    sigma=d['prior']['sign'];width=R(d['prior']['width'])
    A=[(O,Z),(-O,Z),(Z,O),(Z,-O),(O,-sigma),(-O,sigma)]
    const=[(Z,Z,x,False) for x in (O,O,O,O,width,width)]
    sets=[];e=d['noise_um']/d['step_um']
    for p in pts:
        (a,b,c,u,v,h),l,r=T[p]
        assert not h and (u or v) and b>=0 and c>=0
        A.extend([(u,v),(-u,-v)])
        opts={}
        # Independent enclosing box, no support function computation.
        for k in range(even(min(t*(a-abs(u)-abs(v))for t in (l,r))-e),
                       even(max(t*(a+b+c+abs(u)+abs(v))for t in (l,r))+e)+1):
            upper=max((k+half+e)/t for t in (l,r))
            lower=min((k-half-e)/t for t in (l,r))
            opts[k]=[(-c,-b,upper-a,bool(k%2)),(c,b,a-lower,bool(k%2))]
        sets.append(opts)
    C=list(circuits(A));out={}
    for k in product(*sets):
        B=const+sum((D[n] for D,n in zip(sets,k)),[])
        S=set()
        for w in C:
            g=primitive([sum(B[i][j]*a for i,a in w)for j in range(3)])
            strict=any(B[i][3]for i,_ in w)
            if g[0]==g[1]==0:
                if g[2]<int(strict):break
            else:S.add((g,strict))
        else:
            P=sides(k,S)
            if P:out[str(k)]=P
    return out
def main():
    inputs=read('Inputs34');total=0
    for name in sys.argv[1:] or ['base','nominal','linear','wide','reversed','diagonal','tiny','review']:
        d=inputs[name];T=menu(d)
        records=json.loads(gzip.decompress(Path('Intervals34-'+name+'.json.gz').read_bytes()))
        import ast
        n=0
        for q,cert in records.items():
            pts=ast.literal_eval(q)
            found=audit(d,pts,T)
            assert found==cert,(name,pts,[(k,cert.get(k),found.get(k))for k in set(cert)|set(found) if cert.get(k)!=found.get(k)][:2])
            n+=len(found)
        total+=n
        print(name,n,'exact entries verified')
    print(total,'total entries, including repeated records across conditions')
if __name__=='__main__':main()
