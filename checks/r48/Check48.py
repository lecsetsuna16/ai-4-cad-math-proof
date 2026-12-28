"""Exact arithmetic spot checks. Python standard library. No CAD or network dependency.
The all-real lower bounds are argued in the companion note, not by the grid alone.
"""
from fractions import Fraction as Q
from itertools import product, combinations
from collections import Counter

def score(p):
    x,y,z=p
    return max(x+y,1-x+z)-Q(5,3)

def encode(p):
    x,y,z=p
    return Q(1,12)+(x+y)/4,Q(1,12)+(1-x+z)/4,x

def inverse(u):
    s,t,x=u
    return x,4*s-Q(1,3)-x,4*t-Q(1,3)+x-1

def test_plate():
    bands=[Q(3,4<<m) for m in range(3,9)]
    counts=Counter()
    for p in product((Q(k,24) for k in range(25)),repeat=3):
        u=encode(p)
        assert all(0<=i<=1 for i in u)
        assert inverse(u)==p
        e=score(p)
        assert 4*(max(u[:2])-Q(1,2))==e
        fail=any(i>=Q(1,2) for i in u[:2])
        if e==0: assert fail
        for g in bands:
            if abs(e)>=g:
                assert fail==(e>0)
                counts[g]+=1
    a=(Q(1),Q(1),Q(0))
    b=(Q(0),Q(0),Q(1))
    c=tuple((x+y)/2 for x,y in zip(a,b))
    assert (score(a),score(b),score(c))==(Q(1,3),Q(1,3),-Q(2,3))
    assert encode(c)==tuple((x+y)/2 for x,y in zip(encode(a),encode(b)))
    print("Exact plate checks (gamma, promised test points)",[(str(t),counts[t])for t in bands])
    print("Reject endpoints, passing midpoint:",score(a),score(b),score(c))

def rank(cols):
    rows=[list(map(Q,r)) for r in cols];k=0
    for j in range(4):
        i=next((i for i in range(k,len(rows)) if rows[i][j]),None)
        if i is None:continue
        rows[i],rows[k]=rows[k],rows[i]
        z=rows[k][j]
        rows[k]=[x/z for x in rows[k]]
        for i in range(k+1,len(rows)):
            a=rows[i][j]
            rows[i]=[x-a*y for x,y in zip(rows[i],rows[k])]
        k+=1
    return k

def pieces(v):
    x,y,z,w=v
    return [(z,w),(x,y),(x-z,y-w)]

def dims(cols):
    return tuple(sum(pair!=(0,0) for pair in group) for group in zip(*(pieces(v)for v in cols)))

def test_bases():
    e=[tuple(int(i==j)for j in range(4))for i in range(4)]
    pool=e+[(1,0,1,0),(0,1,0,1)]
    for i in range(3):
        for v in pool[2*i:2*i+2]:
            assert pieces(v)[i]==(0,0)
    for i,j in combinations(range(3),2):
        assert rank(pool[2*i:2*i+2]+pool[2*j:2*j+2])==4
    active=[(I,dims([pool[i] for i in I])) for I in combinations(range(6),4) if rank([pool[i] for i in I])==4]
    assert dims(e)==(2,2,4)
    assert ((0,1,2,5),(2,3,3)) in active
    assert min(max(d) for i,d in active)==3 and min(sum(d) for i,d in active)==8
    assert all(sum(d)==8 for i,d in active)
    print("Independent sets",len(active),"support counts",Counter(d for _,d in active))
    # One isolated zero per factor, away from all other factor zeros.
    for i,p in enumerate([(7,6,3,4),(3,4,7,6),(5,6,2,2)]):
        P=pieces(tuple(Q(x,10)for x in p))
        assert [k for k,(a,b)in enumerate(P) if a*a+b*b==Q(1,4)]==[i]
        for v in pool:
            a,b=P[i];s,t=pieces(v)[i]
            assert (a*s+b*t!=0)==((s,t)!=(0,0))
    print("PASS: three isolated zero witnesses, directional tests, basis enumeration.")
if __name__=='__main__':
    if not __debug__:raise RuntimeError("enable assertions")
    test_plate()
    test_bases()
