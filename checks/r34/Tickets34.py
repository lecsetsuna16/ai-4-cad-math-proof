"""Evidence for what can/cannot be reused. Independent of the selector.
Inputs of the evaluator stay here. No source is passed into the choice program."""
from Check34 import *
def reports(d,P,x,errors):
    assert ok(d,x)
    T=menu(d);result=[]
    for p,e in zip(P,errors,strict=True):
        assert abs(e)<=d['noise_um']/d['step_um']
        s,u,v=x;r=T[p][0];y=R(p[1],2**d['depth'])
        val=(1-(y-half)**2/(1+y))*d['scale']*sum(i*j for i,j in zip(r,(1,s,s*s,u,v,u*v)))
        code=even(val/d['step_um']+e)
        assert matches(d,T[p],x,code)
        result.append([p,val,e*d['step_um'],code])
    return dict(source=x,peak_um=R(9,2)+s,rows=result)
def action(c,k):
    x=sum(w*n for w,n in zip(c['weights'],k,strict=True))
    l,h=c['gates']
    return 'pass' if x<=l else ('reject' if (x>=h if c['contract']=='hard' else x>h)
         else 'conflict' if c['contract']=='hard' else 'review')
def encode(d,c,x,errors):
    out=reports(d,c['points'],x,errors);k=tuple(t[-1]for t in out['rows'])
    out['code']=k
    if d['contract']==c['contract']:out['action']=action(c,k)
    return out
def main():
    D=read('Inputs34');T=read('Tests34')
    old=T['base']['S']['selected'];new=read('Extra34')['triple']['successes'][-1]
    low=(R(2,5),-R(1,20),-R(1,20));mid=(R(51,100),-R(1,20),-R(1,20))
    P=encode(D['base'],old,low,(R(1,10),R(1,10)))
    Q=encode(D['review'],old,mid,(-R(1,10),-R(1,10)))
    assert P['code']==Q['code']==(3,4) and P['action']=='pass'
    a=(R(2,5),R(2,15),-R(2,15));b=(R(3,5),-R(2,15),R(2,15))
    X,Y=(encode(D['wide'],old,x,(0,0)) for x in (a,b))
    for t in X,Y:t.pop('action',None)
    assert X['rows']==Y['rows']
    A,B=(encode(D['wide'],new,x,(0,0,0)) for x in (a,b))
    assert A['action']=='pass' and B['action']=='reject'
    # Additional counterexample: this pair fools all checks of just the two endpoints.
    trio=[(1,8),(3,8),(5,8)]
    Z=[reports(D['base'],trio,(i,-i,-i),(0,0,0)) for i in (R(0),R(1))]
    assert all(all(v[3]==0 for v in r['rows']) for r in Z)
    rec=dict(certified=P,review_conflict=Q,wide_old=[X,Y],wide_correct=[A,B],zero_pair=Z)
    Path('Tickets34.json').write_text(json.dumps(rec,indent=1,default=str))
    print(P,Q,A,B)
if __name__=='__main__':main()
