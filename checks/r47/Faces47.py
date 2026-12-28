"""Small exact contact certificates for maxima of affine residuals on an independent box."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json
def dot(row,x):return sum(k*t for k,t in zip(row,x))-row[-1]
def solve(v):
    A=[list(row)for row in v]
    n=len(A)
    for i in range(n):
        u=next((j for j in range(i,n)if A[j][i]),None)
        if u is None:return
        A[u],A[i]=A[i],A[u];A[i]=[a/A[i][i] for a in A[i]]
        for j in range(n):
            if j!=i:A[j]=[x-y*A[j][i]for x,y in zip(A[j],A[i])]
    return tuple(a[-1]for a in A)
def proof(R):
    d=len(R[0])-1;rows=[tuple(map(F,a))for a in R];sc=[set(j for j,t in enumerate(a[:-1])if t)for a in rows]
    allrows=rows+[tuple(F(sign*(i==j))for i in range(d))+(F(sign==1),)for j in range(d)for sign in [1,-1]]
    V=set()
    for M in combinations(allrows,d):
        p=solve(M)
        if p is not None and max(dot(a,p)for a in allrows)<=0:V.add(p)
    if not V:return dict(status='empty passing polytope')
    act=lambda p:tuple(i for i,a in enumerate(rows)if dot(a,p)==0)
    support=lambda I:sorted(set().union(*(sc[i]for i in I)))
    sub={act(p)for p in V}
    mov=[i for i,A in enumerate(sc) if len(A)>1 or
           (A and (rows[i][-1]/rows[i][min(A)]).denominator.bit_count()>1)]
    # A singleton cut on a binary grid can be classified at constant cost for a hard promise.
    valid=lambda T:support([i for i in T if i in mov])
    masks=[valid(I)for I in sub]
    u=sorted(set().union(*masks));k=max(map(len,masks))
    points={}
    for p in product([F(1,3),F(2,3),F(1,5),F(4,5),F(1,6),F(5,6)],repeat=d):
        if max(dot(r,p)for r in rows)!=0:continue
        I=act(p);J=valid(I)
        if not J:continue
        if I in points:continue
        v=next((q for q in product([-1,0,1],repeat=d)if
                all(dot(rows[i],q)+rows[i][-1]<0 for i in I)),None)
        if v is not None:points[I]=(p,v,J)
    fields=sorted(set().union(*(set(v[-1]) for v in points.values())))
    m=max([0]+[len(v[-1])for v in points.values()])
    # Pilot by box upper supports. No other subproblems or pilot bits are used.
    def pilot():
        def plans(d,n):
            if not d:
                if n==0:yield ()
                return
            for i in range(n+1):
                for w in plans(d-1,n-i):yield(i,)+w
        for n in range(7):
            for shape in plans(d,n):
                good=True
                for word in product(*(range(1<<a)for a in shape)):
                    def peak(r):
                        return dot(r,[F(p+int(t>0),2**a)for p,a,t in zip(word,shape,r)])
                    I=[i for i in mov if peak(rows[i])>0]
                    if len(support(I))>k:good=False;break
                if good:return shape
    return dict(status='certified' if k==m and fields==u else 'partial',
        vertices=sorted(V),rawMax=max(len(support(I))for I in sub),activeFields=u,fixed=[len(fields),len(u)],adaptive=[m,k],
        moving=mov,pivot=[(I,*v)for I,v in points.items()],pilot=pilot())
def run():
    J=json.loads(Path('MaxInputs47.json').read_text())
    T={s:proof(R)for s,R in J.items()}
    for k,p in T.items():
        print(k,p['status'],p['rawMax'],p['fixed'],p['adaptive'],'pilot',p['pilot'])
    Path('Faces47.json').write_text(json.dumps(T,default=str,indent=1)+'\n')
if __name__=='__main__':run()
