"""Difference constraints. Enumerate directed simple cycles with parallel arcs.
Compare their edge supports with independent minor-based ray enumeration."""
from Core35 import *
def incidence(A):
    E=[]
    for j,n in enumerate(A):
        # Node 3 is the zero potential.
        u=(*n,-sum(n));positive=[i for i,v in enumerate(u)if v>0]
        negative=[i for i,v in enumerate(u)if v<0]
        if len(positive)!=1 or len(negative)!=1:return None
        E.append((negative[0],positive[0]))
    return E
def simple(E):
    out=set()
    def walk(x,seen,sofar):
        for j,(a,b)in enumerate(E):
            if a!=x:continue
            if b==seen[0]:out.add(tuple(sorted(sofar+[j])))
            elif b not in seen:walk(b,seen+[b],sofar+[j])
    for s in set(a for a,b in E):walk(s,[s],[])
    return out
def test():
    P,I,e,R=synthetic(None,beta=O)
    A=[r[0] for r in assemble(P,R)]
    E=incidence(A);C=simple(E)
    assert C=={tuple(i for i,w in r)for r in rays(tuple(A))}
    assert all(w==1 for r in rays(tuple(A)) for i,w in r)
    print('incidence rows',len(E),'directed simple cycles',len(C))
    for args in [synthetic(None),synthetic(beta=O)]:
        assert incidence([x[0] for x in assemble(args[0],args[-1])])is None
    E=[(0,1),(1,2),(2,0),(1,0),(2,1),(0,2)]
    h=(-1,-1,-1,2,2,2)
    assert sorted(sum(h[i] for i in c) for c in simple(E))==[-3,1,1,1,6]
    def ok(W):
        for C in simple([(0,1),(1,0)]):
            val=sum(W[i][0] for i in C)
            if val<0 or val==0 and any(W[i][1] for i in C):return False
        return True
    assert ok([(1,False),(-1,False)]) and not ok([(1,True),(-1,False)])
    G=F(1,100)
    # quantized scalar: narrowing the gain can puncture a previously full interval
    for r in (F(249,99),F(251,99)):
        assert round((1-2*G)*r)==2 and round(r)==3
    assert [round((1-G)*r) for r in (F(249,99),F(251,99))]==[2,3]
    assert rays(((0,0,0),))==(((0,O),),)
    assert not rays(((O,0,0),(O,0,0)))
    assert len(rays(((O,0,0),(O,0,0),(-O,0,0))))==2
    assert rays(())==()
    print('PASS strict-cycle and transfer regression ingredients, zero and duplicate rows')
if __name__=='__main__':test()
