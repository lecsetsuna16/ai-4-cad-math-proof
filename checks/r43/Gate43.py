"""Exact solver on a declared radial-patch atlas. No review solutions or hidden datasets."""
from Linear43 import *
import json,csv
from pathlib import Path
from copy import deepcopy
def apex(z):
    if z['trim']=='removeCircle':return F(9,64)
    if z['trim']=='removeSquare':return F(5,36)
    return F(1,4)
def gate(p,b,h):
    # homogeneous numerator minus h times denominator
    return plus(mul(typ(p['rim']),(4-h)*(1-b)),mul(minus(typ(p['moment']),mul(typ(p['weight']),h)),b))
def at(p,x,u,v):
    r,w,c=[val(typ(p[f]),x)for f in ('rim','weight','moment')]
    b=4*u*(1-u)*v*(1-v)
    return (4*r*(1-b)+c*b)/(r*(1-b)+w*b)
def base(z):
    T={};n=len(z['vars'])
    for k,(l,u)in enumerate(z['box']):
        V=(F(0),)+tuple(F(i==k)for i in range(n))
        T['lo'+str(k)]=((F(l),)+mul(V[1:],-1),False)
        T['hi'+str(k)]=((-F(u),)+V[1:],True)
        if str(k)in z['exact']:
            v=(-F(z['exact'][str(k)]),)+V[1:];T['eq'+str(k)]=(v,False);T['neg'+str(k)]=(mul(v,-1),False)
    for k,p in enumerate(z['poles']):
        Q,W=typ(p['moment']),typ(p['weight']);l,h=map(F,p['code'])
        T['cl'+str(k)]=(minus(mul(W,l),Q),False)
        T['ch'+str(k)]=(minus(Q,mul(W,h)),True)
    for i,(k,x,y,h,r,e) in enumerate(z['old']):
        s,t,d,eps=map(F,(x,y,h,e));b=4*s*(1-s)*t*(1-t)
        lo,hi=d*(r-F(1,2))-eps,d*(r+F(1,2))+eps
        T['a'+str(i)]=(mul(gate(z['poles'][k],b,lo),-1),bool(r%2))
        T['b'+str(i)]=(gate(z['poles'][k],b,hi),bool(r%2))
    return T
def systems(z,promise):
    h=F(9,2)if promise else F(5);H=F(11,2)if promise else F(5)
    B=apex(z);R=base(z);A={};O={};U={}
    for i,p in enumerate(z['poles']):
        cut=i in z['region'];small=cut and z['trim']!='quarterU'
        A['g'+str(i)]=gate(p,B,h),False
        O['o'+str(i)]=gate(p,F(7,64)if small else B,F(5)),False
        cond=mul(gate(p,B,H),-1)
        U['peak'+str(i)]={**R,'risk'+str(i):(cond,not promise)}
        if cut:
            test={'risk'+str(i):(cond,not promise or z['trim']=='quarterU')}
            U['local'+str(i)]={**R,**test}
            U['only'+str(i)]={**R,**O,**test}
    for i in z['region']:U['only'+str(i)].update(O)
    return {'raw':R,'good':{**R,**A},**U}
def witness(z,x,i,promise):
    p=z['poles'][i]
    for b in range(3,100):
        u,v={'base':(F(1,2),F(1,2)),'removeSquare':(F(1,6),F(1,2)),'removeCircle':(F(1,4),F(1,4)),
             'quarterU':(F(1,2)-F(1,2**b),)*2}[z['trim']]
        y=at(p,x,u,v)
        if (y>=F(11,2)if promise else y>5):return i,u,v,y
    raise RuntimeError('open-set reconstruction not resolved')
def allowed(z):
    assert z['shape'] in ([1,1],[4,2]) and len(z['poles'])==z['shape'][0]*z['shape'][1]
    assert z['trim'] in ['base','removeSquare','removeCircle','quarterU']
    if z['shape']==[4,2]:
        assert z['holes']==[[1,1,'1/8'],[3,1,'1/8']] and z['trim']=='base'
    else:assert z['holes']==[['1/16','1/3','1/32'],['15/16','2/3','1/32']]
    for p in z['poles']:
        assert p['code'][0]>=4
        assert all(val(typ(p[f]),x)>0 for f in ['rim','weight']for x in product(*(tuple(map(F,b)) for b in z['box'])))
    for i,u,v,d,r,e in z['old']:
        u=F(u);v=F(v);assert 0<=u<=1 and 0<=v<=1 and F(d)>0 and F(e)>=0
        assert z['trim']=='base' and (i not in z['region'] or not(F(1,8)<u<F(7,8)and F(1,8)<v<F(7,8)))
        x=u+i%z['shape'][0];y=v+i//z['shape'][0]
        assert all((x-F(a))**2+(y-F(b))**2>=F(t)**2 for a,b,t in z['holes'])
def solve(z,promise):
    allowed(z)
    S=systems(z,promise);out={k:result(v)for k,v in S.items()}
    A=out['good'];pieces={}
    for kind in ('peak','local','only'):
        names=[t for t in out if t.startswith(kind)and 'point'in out[t]]
        pieces[kind]=bool(names)
        if kind=='peak':continue
        pairs={}
        if 'point'in A and names:
            T=names[0];g,b=A['point'],out[T]['point']
            pairs['code']=[g,b,witness(z,b,int(T[len(kind):]),promise)]
            for T in names:
                r=crossing(A,out[T])
                if r!=None:
                    g=fiber(S['good'],r)['point'];b=fiber(S[T],r)['point']
                    pairs['same']=[g,b,witness(z,b,int(T[len(kind):]),promise)]
                    break
        pieces[kind+'Pairs']=pairs
    raw='point'in out['raw'];a='point'in A
    label=('conflict' if not raw else 'promise_empty'if not(a or pieces['peak']) else
           'pass' if not pieces['peak']else 'reject' if not a else 'mixed')
    return dict(name=z['name'],contract='gap'if promise else 'hard',status=label,raw=raw,good=a,**pieces,certs=out)
def run():
    Z=json.loads(Path('Input43.json').read_bytes());res=[];tab=[]
    for z in Z:
        for flag in [False,True]:
            a=solve(z,flag);res.append(a)
            row={k:a[k]for k in ('name','contract','status','raw','good','peak','local','only')}
            row.update(share_code='code'in a['localPairs'],share_weight='same'in a['localPairs'],
                       exclusive_code='code'in a['onlyPairs'],exclusive_weight='same'in a['onlyPairs'],
                       good_weight=interval(a['certs']['good']),bad_local_weights='|'.join(interval(v)for k,v in a['certs'].items()if k.startswith('local')))
            tab.append(row)
            if not flag or z['name']in ('open','halflow','halfhigh','apex_excluded'):
                print(z['name'],a['contract'],a['status'],row['good_weight'],row['bad_local_weights'],row['share_weight'])
    with open('Gates43.csv','w',newline='',encoding='utf8')as f:
        w=csv.DictWriter(f,fieldnames=tab[0]);w.writeheader();w.writerows(tab)
    Path('Gates43.json').write_text(json.dumps(res,default=str,separators=(',',':')),encoding='utf8')
if __name__=='__main__':run()
