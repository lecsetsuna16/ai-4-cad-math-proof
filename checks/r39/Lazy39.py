"""Budgeted active constraint generation. Fractions only. No CAD files or precomputed replies."""
from fractions import Fraction as F
from Table38 import select_actions
from Price38 import Pricer
import json
from pathlib import Path
from itertools import product

K=20
B=F(3,4)
# s and step, in micrometres. The first ten measurements are on the retained v=0 edge.
rays={'mid':(F(0),F(1,2))}
rays.update({'r'+str(i+4):(F(i,4),F(2))for i in range(-4,5)})
names=list(rays)+['z'+str(i+1)for i in range(K)]
bill={n:2 if n in rays and abs(rays[n][0])==1 else 1 for n in names}
alphabet={n:[8,9,10]if n=='mid'else [2,3]if n in rays else[4,5,6]for n in names}
def edge(s,x,y):return 5+x+s*y-(1-s*s)/2
def physical(s):return (1+s)/(3-s)
def code(w):
    x,y,b=w
    return [round(edge(s,x,y)/step)for s,step in rays.values()]+[round(F(9,2)+x+F(v,4))for v in b]
def bad(w):return w[0]+abs(w[1])>0
def label(w):return 'reject'if bad(w)else 'pass'
def interval(rows):
    # a*x <= b or a*x < b
    l=None;u=None;tl=tu=False
    for a,b,t in rows:
        if not a:
            if b<0 or b==0 and t:return None
        elif a<0:
            if l is None or b/a>l:l=b/a;tl=t
            elif l==b/a:tl=tl or t
        elif u is None or b/a<u:u=b/a;tu=t
        elif b/a==u:tu=tu or t
    assert l is not None and u is not None
    if l<u or (l==u and not(tl or tu)):return (l+u)/2
def solve(rows):
    T=[(F(a),F(b),F(c),strict)for a,b,c,strict in rows]
    H=[(a,c,z)for a,b,c,z in T if not b]
    for a,b,c,t in T:
        if b>0:
            for d,e,f,r in T:
                if e<0:H.append((-e*a+b*d,-e*c+b*f,t or r))
    x=interval(H)
    if x is not None:
        y=interval([(b,c-a*x,t)for a,b,c,t in T]);assert y is not None
        return x,y
def oracle(path,ans):
    H=[(i,j,B,False)for i,j in ((1,0),(-1,0),(0,1),(0,-1))]
    z=[0]*K;live={}
    for name,k in path:
        if name in rays:
            s,d=rays[name];c=edge(s,0,0)
            H.extend([(1,s,d*(k+F(1,2))-c,k%2),(-1,-s,c-d*(k-F(1,2)),k%2)])
        else:
            # f(0,j/K) in s-coordinates is 4.5+x+z_j/4.
            a=F(k-5);b=F(k-4)
            H.extend([(1,0,b+F(1,4),k%2),(-1,0,-a+F(1,4),k%2)])
            live[int(name[1:])-1]=(a,b,k%2)
    # The opposite of pass has two open branches. The opposite of reject is closed.
    sides=[[(-1,a,0,True)]for a in [-1,1]] if ans=='pass'else [[(1,-1,0,False),(1,1,0,False)]]
    for add in sides:
        r=solve(H+add)
        if r is not None:
            for j,(a,b,t) in live.items():
                z[j]=interval([(F(1),F(1),0),(-F(1),F(1),0),(F(1),4*(b-r[0]),t),(-F(1),4*(r[0]-a),t)])
                assert z[j] is not None
            w=(*r,tuple(z))
            assert label(w)!=ans and all(code(w)[names.index(n)]==k for n,k in path)
            return w
def visit(t,path=(),unseen=False):
    if isinstance(t,str):yield path,t,unseen;return
    n,pairs=t;branches=dict(pairs)
    assert n not in dict(path)
    for k in alphabet[n]:
        yield from visit(branches.get(k,'pass'),path+((n,k),),unseen or k not in branches)
def curve(w,s,v):
    x,y,z=w
    a=v*K;j=min(int(a),K-1);Z=(0,*z)
    return edge(s,x,y)+(1-s*s)*((1-a+j)*Z[j]+(a-j)*Z[j+1])/4
def check_chart(w):
    # Redeclare each point over one of two rational subcharts, transport physical menu.
    for s in [p[0]for p in rays.values()]:
        t=(s+1)/2
        face=int(t>F(1,2));local=2*t-face
        a=(face+local)/2;u=a/(2-a)
        assert u==physical(s)
        for v in [F(0),F(1,5),F(137,151),F(1)]:
            assert curve(w,4*u/(1+u)-1,v)==curve(w,2*a-1,v)
def run(missing=True):
    rows=[(-B,F(0),(0,)*K),(B,B,(0,)*K)]
    log=[]
    while True:
        m=select_actions(names,[bill[n]for n in names],rows,bad,code)
        p=Pricer(m,False).solve()
        val=p['value'];T=p['tree']
        leaves=list(visit(T))
        if missing:leaves.sort(key=lambda l:not l[2])
        assert max(sum(bill[n]for n,k in path)for path,y,new in leaves)==val
        out=dict(n=len(rows),value=val,tree=T,leaves=len(leaves),checked=0)
        for path,ans,new in leaves:
            out['checked']+=1
            w=oracle(path,ans)
            if w is not None:
                assert all(code(w)!=code(z)or bad(w)!=bad(z)for z in rows)
                out.update(path=path,label=label(w),unseen=new,source=w)
                rows.append(w);break
        log.append(out)
        if w is None:break
    assert val==4 and (not missing or any(w.get('unseen')for w in log))
    for z in rows:check_chart(z)
    # z signs at x=0 realize 2**K words in retained interior samples.
    assert all([round(curve((0,0,(F(i),)*K),F(0),F(l,K))) for l in range(1,K+1)]==[r]*K for i,r in [(-1,4),(1,5)])
    # independent lower obstruction on a common good-source path
    good=(F(0),F(0),(0,)*K)
    for j in [-1,1]:
        b=(F(0),F(j,8),(0,)*K)
        assert not bad(good)and bad(b)
        assert [n for n,a,c in zip(names,code(good),code(b))if a!=c]==['r'+str(4+4*j)]
    poly=[1]+[0]*val
    for n,c in bill.items():
        for i in range(val,c-1,-1):poly[i]+=poly[i-c]*(len(alphabet[n])-1)
    Y=dict(menu=names,bill=bill,map=[(k,physical(v[0]),v[1])for k,v in rays.items()],
         bound=sum(poly),rows=rows,log=log,signature_count_lower=2**K)
    Path('Lazy39.json' if missing else 'Ordered39.json').write_text(json.dumps(Y,indent=1,default=str)+'\n',encoding='utf8')
    print('price, executed leaf checks, missing-answer refutations, feature count')
    print([k['value']for k in log],sum(k['checked']for k in log),sum(bool(k.get('unseen'))for k in log),sum(poly))
    print(log[-1])
if __name__=='__main__':run(False);run()
