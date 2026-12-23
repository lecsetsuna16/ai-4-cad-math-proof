"""Explicit follow-up after failure of pair certificate. No witness access."""
from Choose34 import *
from Generate34 import cases
from math import gcd
def triple(d):
    assert d['contract']=='hard'
    M=table(d);pr=domain(d);e=d['noise_um']/d['step_um']
    # Representative with smallest enclosure loss, per response type.
    best={}
    for p,rd in M.items():
        r=rd[0]
        val=(probedata(rd,e,pr)[1],p)
        if r not in best or val<best[r]:best[r]=val
    out=[];checked=0
    for a in combinations(best,3):
        def minor(i,j):
            return a[i][3]*a[j][4]-a[j][3]*a[i][4]
        w=[minor(1,2),minor(2,0),minor(0,1)]
        if min(w)<=0<=max(w):continue
        checked+=1;w=[x/w[-1] for x in w]
        combo=tuple(sum(x*r[i] for x,r in zip(w,a)) for i in range(6))
        assert combo[3]==combo[4]==0
        P=[best[r][1] for r in a]
        coef=[x*probedata(M[p],e,pr)[0] for x,p in zip(w,P)]
        err=sum(x*best[r][0] for x,r in zip(w,a))
        l,h=support(pr,combo[3:])
        L=signal(combo,H-d['gamma'])+h+err
        U=signal(combo,H+d['gamma'])+l-err
        if L<U:
            out.append(dict(contract='hard',points=P,ideal=combo,natural=w,weights=coef,error=err,
                    residual=[l,h],gates=[L,U],margin=U-L,structure=structure(pr,a)[0]))
    return dict(candidates=checked,successes=out)
def other():
    # Two-position frontier bound; no claim of necessity with rounded open endpoints.
    from Project34 import row
    from Lab34 import reach
    result={}
    for name in ['base','wide','noisy','coarse','scale','shift']:
        d=cases()[name];m=table(d);g=d['gamma'];e=d['noise_um']/d['step_um']
        pr=domain(d);wins=[];tested=0
        for p,(a,l,h) in m.items():
            if signs(a)[1:] not in [('+','0'),('0','+')]:continue
            for q,rd in m.items():
                if signs(rd[0])[1:]!=('-','-'):continue
                assert pr[0]==1 and not a[-1]
                tested+=1
                trans={};ok=True
                for k in range(round(min((signal(a,Z)-a[3]-a[4])*t for t in (l,h))-e),
                               round(max((signal(a,O)+a[3]+a[4])*t for t in (l,h))+e)+1):
                    left,right=row(m[p],k,e)
                    c=a[3]+a[4]
                    x=max(-O,(-left[2]-a[1]*(H-g)-a[2]*(H-g)**2)/c)
                    y=min(O,(right[2]-a[1]*(H+g)-a[2]*(H+g)**2)/c)
                    def args(w,other):return (w,other) if a[3] else (other,w)
                    low=None if x>1 else reach(rd,e,(H-g,*args(x,max(-O,x-pr[1]))))[1]
                    high=None if y< -1 else reach(rd,e,(H+g,*args(y,min(O,y+pr[1]))))[0]
                    if low!=None and high!=None and low>=high:
                        ok=False;break
                    trans[k]=[low,high]
                if ok:wins.append(([p,q],trans))
        result[name]=dict(tested=tested,additional_type_success=len(wins),example=wins[:1],
                         sites=[x[0] for x in wins])
    return result
if __name__=='__main__':
    d=cases()['wide'];v=triple(d)
    print(v)
    assert v['successes']
    y=other()
    print([(k,t['tested'],t['additional_type_success'])for k,t in y.items()])
    put('Extra34.json',dict(triple=v,frontier=y))
