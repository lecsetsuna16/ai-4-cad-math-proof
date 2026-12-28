"""Check four new failures, full five-bit lower bound, real-valued costs in the paper."""
from CheckNets45 import *
def nm(r):
    lo=math.isqrt(int(r*10**24))
    assert Q(lo,10**12)**2<=r<Q(lo+1,10**12)**2
    return (lo-5*10**12,lo-5*10**12+1)
def run():
    A=load('Attack45')
    assert [(k,Q(h))for k,h,_,_ in A]==[(k,Q(1,v)) for k in 'AB'for v in (32,128)]
    for k,h,q,R in A:
        C=source(R,Q(h))
        d,p=read('Spec45.json')['tables'][k]
        rows=[(Q(x,d),Q(y,d))for x,y in p];q=tuple(map(Q,q))
        a=max(s2(C,v)for v in rows);b=s2(C,q)
        assert keep(*q)and a<=25 and b>Q(501,100)**2
        print(k,h,q,nm(a),nm(b))
    table=read('Grid44.json')['lower'];rows=menu(32)
    assert len(rows)==1059
    cuts=[]
    for a,b,c,d in table:
        cuts.append(sum(1<<i for i,(u,v)in enumerate(rows)if
             2*(a*u+b*v)>d*(u*u+v*v)+c))
    print('all 1059 five-bit positions',check_minimum(len(rows),cuts,8))
    W=load('Nets45')
    for name in ['Grid20','Ring10','Ring50']:
        T=load(name);rows=pts(T['menu'])
        if name!='Ring10':rows=[rows[i]for i in T['chosen']]
        if name=='Ring50':q,R=W['other']['height']
        else:
            R=next(r for r in W['complete']if r['case']==name and r['id']==0);q=R['q']
        q=tuple(map(Q,q));C=source(R,Q(T['h']))
        if name=='Grid20':
            assert q==(0,Q(3,8))and q in rows;rows.remove(q)
        print(name,'resolution 1e-9 nm',nm(max(s2(C,x)for x in rows)),nm(s2(C,q)))
    print('PASS extra witnesses 4 and direct five-bit grid')
if __name__=='__main__':run()
