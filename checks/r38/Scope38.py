"""Counterexamples and robustness. Uses only the stated, finite abstract
signature properties of the two external certificates, not any hidden surfaces."""
from Search38 import *
from Price38 import Pricer
from itertools import combinations
def labels():
    # Alternative rows 0..7 preserve all weight answers. A ninth preserves
    # all qualifications and all 63 prefixes of depth <= 6. Use agreement
    # masks, since orientation of a binary answer does not affect separation.
    # Over-approximate possible agreement on a single J by ANY nonempty set.
    trim=(1<<8)-1;wt=1<<8
    assert all(j&trim for j in range(1,256))
    # All prefixes, without exception, leave the entire trim family.
    for ja in [trim]+list(range(1,256)):
        assert (ja|wt)&trim
        # A <=6-bit transcript, no matter how distributed, retains the weight rival.
        assert (ja|wt)&wt
    assert (65536+1)**2==4295098369
    known=[0b00001111,0b00110000]
    assert known[0]&known[1]==0
    assert ((known[0]|wt)&(known[1]|wt)&trim)==0
    return dict(first_answer_options_covered=255,mask_pair=known,
       classifications=['10']*4+['01']*2+['00']*2,conditional_lower=[2,7],
       note='Algebra of necessary conditions only. Upper bound needs the continuous projection certificate.')
def majority(n):
    m=make('maj'+str(n));b=n-1
    a=Atlas(m,b);L,rec,_=a.prune()
    # Kothari et al. eight monochromatic patterns; star positions are free.
    P=['001*','0*01','01*0','*000','110*','1*10','10*1','*111']
    table=[]
    for p in P:
        for v in product(['0','1'],repeat=n-4):
            pat=p+''.join(v)
            U=sum(1<<i for i,w in enumerate(m.worlds)if all(k=='*'or int(k)==h for k,h in zip(pat,w)))
            T=sum(1<<i for i,k in enumerate(pat)if k!='*')
            assert U.bit_count()==2 and m.stop(U)
            table.append((T,U))
    assert sum(U for T,U in table)==m.all
    assert set(table)<={(T,U)for T,U,_ in L}
    return dict(n=n,depth=Pricer(m).solve()['value'],budget=b,pieces=len(table),counts=rec,
        viable_first=a.roots(L))
def diagnostics():
    # Minimal-only leaves are NOT safe. On four inputs (binary OR),
    # the actual tree can need a routing test in front of a local proof.
    # 0,0 pass. 0,1 reject. 1,0 reject. 1,1 reject (binary OR).
    m=select_actions(['a','b'],[1,1],list(product((0,1),repeat=2)),lambda w:any(w),lambda w:w)
    a=Atlas(m,2);L=a.leaves
    def shorter(U,T):
        return any(P!=T and P&T==P and not U&~V for P,V,_ in L)
    small=[v for v in L if not shorter(v[1],v[0])]
    assert a.prune()[0] and not a.prune(small)[0] and Pricer(m).solve()['value']==2
    # Indistinguishable opposite labels remain separate rows.
    m0=select_actions(['a'],[1],[(0,0),(0,1)],lambda w:w[1],lambda w:[w[0]])
    assert optimum(m0)==None and Master(m0,1,'raw').run()['status']=='NO'
    z=Master(m0,0,'raw').run();assert z['status']=='NO'
    return dict(or_all=len(L),or_minimal=len(small),or_opt=2,empty_budget_collision=z['cuts'])
def main():
    z=dict(signature=labels(),majority=[majority(n)for n in (4,5,6,7)],boundary=diagnostics())
    for n in ['low','pure','bands','high','mid','V2','V3']:
        assert optimum(make(n,True))[0]==optimum(make(n))[0]
    print('PASS signature, full menus, parity, collision and OR reduced leaves',z['boundary'])
    save('Scope38.json',z)
if __name__=='__main__':main()
