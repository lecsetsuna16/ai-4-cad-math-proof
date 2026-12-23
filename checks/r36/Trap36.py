"""One-weight audit and two order-of-quantifier regressions."""
from Param36 import *
h=Q(1,2);g=Q(3,5);d=Q(1,100);f=Q(1,260);O=Q(1)
def example(eta):
    P=[row([(-1,)],(O/3,)),row([(1,)],(O/3,))]
    p=[((h-d,),(0,1)),((h-d,),(-Q(3,4),1)),((h,O/6),(-1,))]
    for c,A in p:
        v=[evalq(c,s)+z*evalq(A,s) for s,z in product((-1,1),(-O/3,O/3))]
        assert min(v)-eta>-h and max(v)+eta<1+h
    B=[{k:make_band(c,[a],[0],O,O,k,eta) for k in (0,1)}for c,a in p]
    return Solver(P,B,marks=(0,Q(3,4)))
def critical():
    out={}
    knots=[Q(0),Q(3,1100),f,d,Q(1,46),Q(1,32),O/20]
    for e in sorted(set(knots+[x+z*Q(1,10**9) for z in [-1,1] for x in knots[1:-1]])):
        s=example(e);X=s.report((0,1,2),True)
        Y=[sorted(symbols(k) for k,v in s.flat((0,1,2)).items()if v&z)for z in s.anchors]
        assert bool(X['endpoint_common'])==(e>f) and ((1,1,1) in X['endpoint_common'])==(e>d)
        core=set()
        if e>=O/32:core.update([(0,0,0),(0,1,0)])
        if e>O/32:core.add((0,1,1))
        full=core|{(1,1,0),(1,1,1)}
        if e>Q(3,1100):full.add((1,0,0))
        for k,t in [((1,0,0),f),((1,1,1),d),((1,1,0),O/46)]:
            if e>t:core.add(k)
        assert set(X['common'])==full and set(X['endpoint_common'])==core
        out[str(e)]=dict(endsets=Y,summary=X)
        if e==d:
            assert X['intervals']['1,1,1']==['[-1,0)','(3/4,1]']
        print(e,'ends',X['endpoint_common'],'sides',X['common'])
    for s,w in [(-g,Q(3,5)),(O,Q(5,4))]:
        z=(w-1)/(w+1)
        assert all(round(x)==1 for x in (h-d+s*z,h-d+(s-Q(3,4))*z,h+s/6-z))
    save('Trap36.json',out)
def regressions():
    P=[row([(q,)],(O/4,)) for q in (-1,1)]
    def make(c,k,e=0):return make_band(c,[(1,)],[0],O,O,k,e)
    # Both actual target values are strictly inside the two promised sides.
    C=(Q(0),O,4*O)
    s=Solver(P,[{k:make(C,k)for k in range(-1,6)}])
    r=s.report([0],True)
    assert not r['endpoint_common'] and (2,) in r['common']
    for x in [-Q(9,10),Q(13,20)]:assert evalq(C,x)==Q(117,50)
    # A separate minima test with only two zero-normal inequalities.
    Qs=[-Q(49,25),-Q(81,25)]
    m=Solver(P,[{0:make_band((v,0,4),[()],[0],O,O,0,0)}for v in Qs])
    assert not m.get((0,1),(0,0)) and all(m.get([i],[0])&M for i in [0,1] for M in [m.left,m.right])
    # No root sign change but exactly one point is forbidden.
    U=Solver(P,[{0:[row([()],(0,0,1),True)]}])
    assert U.Y.display(U.get((0,),(0,)))==['[-1,0)','(0,1]']
    # Rank loss at an isolated parameter and a compulsory equality.
    J=Solver(P,[{0:[row([(0,1)],(-O/10,))]}])
    assert J.Y.display(J.get([0],[0]))==['[-1,-2/5]','[2/5,1]']
    print('PASS interior, inconsistent extrema, even root, rank loss')
    save('Interior36.json',r)
if __name__=='__main__':critical();regressions()
