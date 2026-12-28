"""A limitation of row-union ranks. Exact 3D coplanar kernels and taking a near-singular basis."""
from fractions import Fraction as Q
from itertools import combinations,product
from Basis48 import solve,span,codec,dot

def example():
    A=(((0,1,0),(0,0,1)), ((1,0,0),(0,0,1)), ((1,-1,0),(0,0,1)))
    s=solve(3,A,[1]*3)
    J=tuple(combinations(range(3),2))
    for k in (1,2,3):
        for S in combinations(range(3),k):
            assert len(set().union(*(J[i] for i in S)))>=len(span(sum((A[i] for i in S),())))
    assert s['adaptive']['adaptive']==3
    e=[]
    for k in (4,8,12,16):
        t=Q(1,1<<k)
        # columns approach the three required kernel lines.
        cols=((1,0,0),(0,1,0),(1,1,t))
        c=codec(cols)
        normalrows=[tuple(v/h for v in w) for w,h in zip(c['rows'],c['scale'])]
        # Sensitivity to horizontal changes of the normalized encoding.
        flat=max(abs(w[0])+abs(w[1]) for w in normalrows)
        leak=dot(A[2][1],cols[2])
        assert flat==t/(1+t) and leak==t
        e.append(dict(tilt=t,rows=normalrows,horizontal=flat,leak=leak))
    # Radii 1/4,1/3,2/5. Interior regular rational pivots.
    radii=(Q(1,4),Q(1,3),Q(2,5))
    piv=[]
    for j,r in enumerate(radii):
        v=3*r/5;z=4*r/5
        p=((Q(1,2),v,z),(v,Q(1,2),z),(v+Q(1,4),Q(1,4),z))[j]
        assert [i for i,a in enumerate(A) if sum(dot(w,p)**2 for w in a)==radii[i]**2]==[j]
        piv.append(p)
    return dict(matrices=A,radii=radii,pivots=piv,union_J=J,exact_search=s,near=e)

if __name__=='__main__':
    import json
    print(json.dumps(example(),default=str,separators=(',',':')))
