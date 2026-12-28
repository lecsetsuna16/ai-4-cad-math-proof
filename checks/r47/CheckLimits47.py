"""Independent Cramer reconstruction and direct prefix-pair tests."""
from fractions import Fraction as Q
from pathlib import Path
import json
from itertools import combinations,product
def read(p):return json.loads(Path(p+'.json').read_bytes())
def v(x):return tuple(map(Q,x))
def det(X):
    if len(X)==1:return X[0][0]
    return sum((-1)**i*a*det([r[:i]+r[i+1:]for r in X[1:]]) for i,a in enumerate(X[0])if a)
def test():
    T=read('Faces47');total=0;witness=0
    for name,L in read('MaxInputs47').items():
        rows=[v(e)for e in L];value=T[name];d=len(rows[0])-1;O=range(d)
        def val(e,p):return sum(e[i]*p[i]for i in O)-e[-1]
        pivots=set()
        for n in range(min(len(rows),d)+1):
            for eq in combinations(rows,n):
                for J in combinations(O,n):
                    M=[[e[j]for j in J]for e in eq]
                    t=det(M)if n else 1
                    if not t:continue
                    for r in product([0,1],repeat=d-n):
                        h=dict(zip((j for j in O if j not in J),r))
                        b=[e[-1]-sum(e[j]*s for j,s in h.items())for e in eq]
                        for i,j in enumerate(J):h[j]=det([a[:i]+[c]+a[i+1:]for a,c in zip(M,b)])/t
                        p=tuple(h[j]for j in O)
                        if min(p)>=0 and max(p)<=1 and all(val(e,p)<=0 for e in rows):pivots.add(p)
        assert set(map(v,value['vertices']))==pivots
        total+=len(pivots)
        S=[[i for i in O if e[i]] for e in rows]
        J=[i for i,q in enumerate(S)if len(q)>1 or (q and (rows[i][-1]/rows[i][q[0]]).denominator.bit_count()>1)]
        assert J==value['moving']
        def I(p):return [i for i,e in enumerate(rows)if val(e,p)==0]
        def legal(U):return sorted(set(t for j in U if j in J for t in S[j]))
        lanes=[legal(I(p))for p in pivots];directions=[]
        for A,p,b,G in value['pivot']:
            x=v(p)
            assert 0<min(x)<=max(x)<1 and max(val(e,x)for e in rows)==0 and I(x)==A
            assert all(sum(rows[j][r]*b[r]for r in O)<0 for j in A)
            assert legal(A)==G and all(x[i].denominator.bit_count()>1 for i in G)
            directions.append(G)
            for m in (8,16):
                N=1<<m
                z=[s+Q(u,10000*N)for s,u in zip(x,b)]
                cost=lambda y:max(val(e,y)for e in rows)
                assert cost(z)<0
                for j in G:
                    e=next(i for i in A if rows[i][j])
                    alt=z.copy();alt[j]+=Q(1 if rows[e][j]>0 else -1,40*N)
                    assert [int(t*N)for t in z]==[int(t*N)for t in alt] and cost(alt)>0
                    witness+=1
        def mx(f):return max([0]+list(map(len,f)))
        def tot(f):return len(set(a for r in f for a in r))
        assert value['adaptive']==[mx(directions),mx(lanes)]
        assert value['fixed']==[tot(directions),tot(lanes)]
        # Pilot certificate by exact suprema at endpoints of the coarse cubes.
        K=value['pilot']
        for t in product(*(range(2**i)for i in K)):
            chosen=[]
            for j in J:
                p=[Q(w+int(y>0),2**k) for w,y,k in zip(t,rows[j],K)]
                if val(rows[j],p)>0:chosen.append(j)
            assert len(legal(chosen))<=mx(lanes)
    print('maxima: vertices',total,'pivot comparisons',witness)
def check_bands():
    rays=0
    for s in read('Bands47'):
        p=v(s['p']);a=v(s['anchor']);d=s['d'];m=s['m'];g=Q(s['gamma'])
        def f(x):
            y=[r-t for r,t in zip(x,p)]
            t=sorted(map(abs,y))
            if t[-1]<=2*t[-2]:return 0
            return (1 if max(y)==t[-1]else -1)*(t[-1]-2*t[-2])
        assert len(a)==d and f(a)<=-g and g>0
        for i,b in enumerate(s['alternate']):
            b=v(b)
            assert f(b)>=g and 0<=min(b)<=max(b)<1
            assert sum(t!=u for t,u in zip(a,b))==1 and a[i]!=b[i]
            assert int(a[i]*2**m)==int(b[i]*2**m)
            rays+=1
    print('single smoothness-free anchor comparisons',rays)
if __name__=='__main__':test();check_bands()
