"""Independent verifier. No elimination, solver, candidate selector or exporter imports.
Reconstruct each affine constraint by polarization. Check positive dual multipliers and lifts."""
from fractions import Fraction as R
from itertools import product
from pathlib import Path
from math import comb
import json,gzip,copy
if not __debug__:raise RuntimeError
def read(n):return json.loads(Path(n+'43.json').read_bytes())
def axis(b):return [R(i) for i in b]
def sample(p,x):
    return tuple(R(p[k][0])+sum(R(a)*v for a,v in zip(p[k][1:],x,strict=True))for k in ('rim','weight','moment'))
def raw(p,x,b):
    l,w,h=sample(p,x)
    return (1-b)*4*l+b*h,(1-b)*l+b*w
def signal(p,x,u,v):
    m,d=raw(p,x,4*u*v*(1-u)*(1-v));assert d>0
    return m/d
def maximum(z):
    return {'base':R(1,4),'quarterU':R(1,4),'removeCircle':R(9,64),'removeSquare':R(5,36)}[z['trim']]
def inequalities(z,label,x,kind):
    g=label=='gap';h=R(9,2)if g else R(5);B=R(11,2)if g else R(5)
    A={}
    for i,v in enumerate(x):
        a,b=axis(z['box'][i]);A['lo'+str(i)]=(a-v,False);A['hi'+str(i)]=(v-b,True)
        if str(i)in z['exact']:
            u=R(z['exact'][str(i)]);A['eq'+str(i)]=(v-u,False);A['neg'+str(i)]=(u-v,False)
    for i,p in enumerate(z['poles']):
        r,w,c=sample(p,x);l,u=axis(p['code'])
        A['cl'+str(i)]=l*w-c,False;A['ch'+str(i)]=c-u*w,True
        y,d=raw(p,x,maximum(z))
        if kind=='good':A['g'+str(i)]=(y-h*d,False)
        if kind in (q+str(i)for q in ('local','peak','only')):
            A['risk'+str(i)]=(B*d-y,(not g)or (not kind.startswith('peak')and z['trim']=='quarterU'))
        if kind.startswith('only'):
            m,t=raw(p,x,R(7,64)if i in z['region']and z['trim']!='quarterU'else maximum(z))
            A['o'+str(i)]=m-5*t,False
    for i,(j,u,v,step,r,e)in enumerate(z['old']):
        q,t,d,f=map(R,(u,v,step,e));m,k=raw(z['poles'][j],x,4*q*t*(1-q)*(1-t))
        A['a'+str(i)]=((r-R(1,2))*d-f)*k-m,r%2==1
        A['b'+str(i)]=m-((r+R(1,2))*d+f)*k,r%2==1
    return A
def checkrows(z,label,x,kind,relax=False):
    for a,b in inequalities(z,label,x,kind).values():
        assert a<0 or (a==0 and (relax or not b))
def dual(z,label,kind,P):
    n=len(z['box']);vals=[];strict=False
    assert P and min(map(R,P.values()))>0
    for j in range(-1,n):
        x=[R(i==j)for i in range(n)]
        A=inequalities(z,label,x,kind)
        vals.append(sum(R(q)*A[k][0]for k,q in P.items()))
        strict=any(A[k][1]for k in P)
    assert all(x==vals[0]for x in vals[2:])
    return vals[0],vals[1]-vals[0],strict
def fail(*args):
    a,b,t=dual(*args)
    assert b==0 and (a>0 or (a==0 and t))
def verify(z,label,k,c):
    if 'empty'in c:
        fail(z,label,k,c['empty']);return None
    l,r,u,v=c['range'];l,r=R(l),R(r)
    checkrows(z,label,axis(c['point']),k)
    for j,(w,t)in enumerate(((l,u),(r,v))):
        a,b,s=dual(z,label,k,c['dual'][j])
        assert a+b*w==0 and b==(-1 if j==0 else 1)and t==s
        x=axis(c['tips'][j]);assert x[0]==w
        checkrows(z,label,x,k,t)
    assert l<r or (l==r and not(u or v))
    return l,r,u,v
def contains(I,w):return I is not None and (w>I[0] or(w==I[0] and not I[2]))and(w<I[1] or(w==I[1] and not I[3]))
def intersect(A,B):
    if not A or not B:return False
    m=(max(A[0],B[0])+min(A[1],B[1]))/2
    return contains(A,m)and contains(B,m)
def legal(z,k,x,y):
    a,b=z['shape'];s=k%a+x;t=k//a+y
    return (0<=x<=1 and 0<=y<=1 and
        all((s-R(u))**2+(t-R(v))**2>=R(r)**2 for u,v,r in z['holes']) and
        not(z['trim']=='removeSquare'and max(abs(x-R(1,2)),abs(y-R(1,2)))<R(1,3)) and
        not(z['trim']=='removeCircle'and (x-R(1,2))**2+(y-R(1,2))**2<R(1,8)))
def verify_pair(z,label,kind,entry,share):
    g,b,p=entry;k=p[0];s,t,y=axis(p[1:]);g=axis(g);b=axis(b)
    assert k in z['region']and legal(z,k,s,t)and all(R(1,8)<v<(R(1,2)if z['trim']=='quarterU'else R(7,8))for v in (s,t))
    assert y==signal(z['poles'][k],b,s,t)
    assert (y>5 if label=='hard'else y>=R(11,2))
    checkrows(z,label,g,'good');checkrows(z,label,b,kind+str(k))
    if share:assert g[0]==b[0]
    for x in (g,b):
        for j,u,v,step,r,e in z['old']:
            m=signal(z['poles'][j],x,R(u),R(v));center=R(step)*r
            err=min(R(e),max(-R(e),center-m))
            assert round((m+err)/R(step))==r
def basic(z):
    assert len(z['poles'])==z['shape'][0]*z['shape'][1]
    for p in z['poles']:
        assert p['code'][0]>=4
        for x in product(*(axis(b)for b in z['box'])):
            l,w,_=sample(p,x);assert min(l,w)>0
    for i,p in enumerate(z['poles']):
        assert legal(z,i,*{'removeCircle':(R(1,4),R(1,4)),'removeSquare':(R(1,6),R(1,2))}.get(z['trim'],(R(1,2),R(1,2))))
        assert legal(z,i,R(1,8),R(1,2))
    for k,u,v,*_ in z['old']:assert legal(z,k,R(u),R(v))
    if len(z['poles'])>1:assert all(p['rim']==z['poles'][0]['rim']for p in z['poles'])
def nets(z,x,H,K):
    m,n=z['shape'];H=[[axis(q)for q in row]for row in H]
    assert len(H)==3*m+1 and all(len(r)==3*n+1 for r in H)
    assert all(K[j]==[0]+[i for i in range(h+1)for _ in range(3)]+[h]for j,h in enumerate([m,n]))
    assert min(v[-1]for row in H for v in row)>0
    for k,p in enumerate(z['poles']):
        i,j=k%m,k//m
        for s,t in product([R(i,3)for i in range(4)],repeat=2):
            a=[0]*4
            for l,r in product(range(4),repeat=2):
                f=comb(3,l)*comb(3,r)*s**l*t**r*(1-s)**(3-l)*(1-t)**(3-r)
                for h,v in enumerate(H[3*i+l][3*j+r]):a[h]+=f*v
            X,Y=4*(i+s)/m,2*(j+t)/n
            c,d=raw(p,x,4*s*(1-s)*t*(1-t))
            assert a==[X*d,Y*d,X*Y*d/100+c/1000,d]
def plan(z,K,name):
    label='gap'if name=='gap'else 'hard';depth=K['depth']
    def nxt(u,i,b):
        t=copy.deepcopy(u);B=t['poles'][i-1]['code'] if i else t['box'][0]
        B[1-b]=str(sum(axis(B))/2);return t
    def leaf(u,h,r,upper):
        if upper and 'stop'in r:
            x=axis(r['source'])
            if r['stop']=='noGood':
                fail(u,label,'good',r['dual']);checkrows(u,label,x,'raw')
                assert any(inequalities(u,label,x,'peak'+str(i))['risk'+str(i)][0]<0 or
                     (label=='gap'and inequalities(u,label,x,'peak'+str(i))['risk'+str(i)][0]==0)for i in range(len(u['poles'])))
            else:
                assert r['stop']=='noLocalBad'
                checkrows(u,label,x,'good')
                for i,y in zip(u['region'],r['dual'],strict=True):fail(u,label,'local'+str(i),y)
        elif upper:
            assert h>0 and len(r['children'])==2
            for b,q in enumerate(r['children']):leaf(nxt(u,r['ask'],b),h-1,q,True)
        elif not h:
            checkrows(u,label,axis(r['good']),'good');checkrows(u,label,axis(r['bad']),'local'+str(r['zone']))
            assert r['zone']in u['region']
        else:
            assert [x[0]for x in r['forced']]==list(range(1 if name=='weight'else 1+len(u['poles'])))
            for i,b,c in r['forced']:
                assert b in (0,1)
                leaf(nxt(u,i,b),h-1,c,False)
    leaf(z,depth,K['tree'],True);leaf(z,depth-1,K['impossible'],False)
def main():
    Z={z['name']:z for z in read('Input')}
    for z in Z.values():basic(z)
    count=0
    C=read('Gates');A={}
    for r in C:
        z=Z[r['name']];label=r['contract']
        D={k:verify(z,label,k,c)for k,c in r['certs'].items()}
        assert set(D)=={'good','raw'}|{'peak'+str(i)for i in range(len(z['poles']))}|{s+str(i)for i in z['region']for s in ['local','only']}
        count+=len(D)
        good,non=(D['good']!=None),(D['raw']!=None)
        assert r['raw']==non and r['good']==good
        bad=any(v for k,v in D.items()if k.startswith('peak'))
        assert r['peak']==bad
        assert r['status']==('conflict'if not non else 'promise_empty'if not(good or bad)else 'pass'if not bad else 'mixed'if good else 'reject')
        for k in ['local','only']:
            T=[v for f,v in D.items()if f.startswith(k)and v]
            assert bool(T)==r[k]and bool(r[k+'Pairs'])==(good and bool(T))
            assert ('same'in r[k+'Pairs'])==any(intersect(D['good'],q)for q in T)
            for key,pair in r[k+'Pairs'].items():verify_pair(z,label,k,pair,key=='same')
        A[(z['name'],label)]=r
    V=json.loads(gzip.decompress(Path('Nets43.json.gz').read_bytes()))
    seen=set()
    for p in V['gates']:
        k,l,t=p['name'],p['contract'],p['kind'];a=A[k,l]['localPairs'][t]
        for x,H in zip(a[:2],p['nets'],strict=True):nets(Z[k],axis(x),H,p['knots'])
        seen.add((k,l,t))
    assert seen=={(k,l,n)for(k,l),v in A.items()for n in v['localPairs']}
    T0=read('Plans')
    for k in ['gap','weight','chain']:plan(Z['open'if k=='gap'else'chain'],T0[k],k)
    assert T0['projection']['core']==list(range(6))
    for j,x in T0['projection']['omissions']:
        y=axis(x)
        assert y[0]<R(9,16) or y[0]>R(11,16)
        for tag,(v,b)in inequalities(Z['chain'],'hard',y,'good').items():
            if tag!='g'+str(j):assert v<0 or (not b and not v)
    for i,v in enumerate(V['local']):
        y=axis(v);checkrows(Z['below'],'hard',y,'raw')
        assert inequalities(Z['below'],'hard',y,'good')['g'+str(i)][0]<=0
    print(len(C),'contracts',count,'exact projection certificates',len(seen),'control pairs, budget proofs OK')
if __name__=='__main__':main()
