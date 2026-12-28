"""Check every archived source and exact ranges of unlisted panels. No generator import."""
from fractions import Fraction as Q
from itertools import product
from functools import lru_cache
from pathlib import Path
from Shape47 import action,cross
import json
if not __debug__:raise RuntimeError
def checkpanel(R):
    a=list(map(Q,R['point']));S=list(map(lambda row:tuple(map(Q,row)),R['grid']))
    assert len(a)==3 and len(S)==9 and min(a)>=0 and max(a)<=1
    x,y,z=a;h=[]
    for (i,j),(X,Y,Z,W)in zip(product(range(3),repeat=2),S):
        assert X==2*i and Y==j and W==[1,Q(3,4),1][i]*[1,Q(5,4),1][j]>0
        h.append(1000*(Z-X*Y/100))
    assert all(0<(i-Q(1,4))**2+(j-Q(1,4))**2-Q(1,256) and
                   0<(i-Q(3,4))**2+(j-Q(1,2))**2-Q(1,144)for i,j in product(range(2),repeat=2))
    assert 0<min(h)<=max(h)==Q(R['peak'])==max(h[0],h[8])
    m=R['m']
    if R['kind']=='switch':
        assert h[0]==Q(10,3)+x+y and h[-1]==Q(13,3)-x+z
        assert all(t==2+x for t in h[1:-1])
        assert Q(R['margin'])==Q(3,4<<m) and len(R['paths'])==4
    else:
        assert h==[3+x+y+3*x*y]+[3]*8 and Q(R['margin'])==Q(15,16)
    assert abs(max(h)-5)>=Q(R['margin'])
    # Read the offered pole coordinates back without accessing the driver tuple.
    V=dict(zip('xyz',a))
    V.update(dict(a=(h[0]-Q(10,3))/2,b=(h[8]-Q(10,3))/2,c=h[2]-2))
    if m:assert V['c']==x and 2*V['a']-V['c']==y and 2*V['b']+V['c']-1==z
    for it,policy,asks,replies,stop in R['paths']:
        for k,key in enumerate(asks):
            label=action(m,it,policy,replies[:k])if m else cross(replies[:k])
            assert label==key
            dep=asks[:k+1].count(key)
            seq=min(2**dep-1,int(V[key]*2**dep))
            assert seq%2==int(replies[k])
        label=action(m,it,policy,replies)if m else cross(replies)
        assert label==stop==('pass' if max(h)<5 else 'reject')
    return V
def crosscheck():
    # Explicitly refute each full binary two-query policy by a pair of interior rationals.
    V=[]
    for first,zero,one in product('xy',repeat=3):
        pool={}
        for i,j in product(range(1,128),repeat=2):
            x,y=Q(i,128),Q(j,128);d=3+x+y+3*x*y
            if abs(d-5)<Q(15,16):continue
            p={'x':x,'y':y};a=int(2*p[first]);second=one if a else zero
            b=int(p[second]*(4 if first==second else 2))%2
            pool[a,b,d>5]=[x,y,d]
        key=next((a,b)for a,b in product((0,1),repeat=2)if (a,b,True)in pool and (a,b,False)in pool)
        V.append([first+zero+one,key,pool[key+(False,)],pool[key+(True,)]])
    def walk(s,xy):
        p=cross(s)
        if p in ('x','y'):
            assert len(s)<3
            for b in '01':walk(s+b,{**xy,p:xy[p]+b})
        else:
            (l,L),(r,R)=list(map(cell,[xy['x'],xy['y']]))
            f=lambda x,y:3+x+y+3*x*y
            assert f(L,R)<Q(95,16) if p=='pass'else f(l,r)>Q(65,16)
    walk('',dict(x='',y=''))
    return V
def cell(w):
    k=int('0'+w,2);n=2**len(w)
    return Q(k,n),Q(k+1,n)
def replay():
    T=json.loads(Path('Panels47.json').read_bytes());cnt=0
    for k,sets in T['axisPairs'].items():
        for p in sets:
            a,b=[checkpanel(r)for r in p['records']];i=p['axis'];m=int(k)
            assert all(a[c]==b[c]for c in ('xyz'if i in 'xyz'else 'abc')if c!=i)
            assert int(a[i]*2**(m-1))==int(b[i]*2**(m-1))
            assert a[i]!=b[i]and [Q(t['peak'])for t in p['records']]==[5-Q(3,4<<m),5+Q(3,4<<m)]
            cnt+=2
    for i,p in enumerate(T['crossPairs']):
        a,b=map(checkpanel,p)
        assert all(min(int(a[t]*2**d),2**d-1)==min(int(b[t]*2**d),2**d-1)for t,d in [('x',i),('y',3-i)])
        cnt+=2
    print('full grids',cnt)
# Endpoint-aware Fourier projection for the 3-field alternatives. Interval endpoints are (value,closed).
def valid(L,H):
    a=max(x for x,t in L);b=min(x for x,t in H)
    return a<b or(a==b and all(t for x,t in L+H if x==a))
def possible(rows,mode,m,case):
    # case=0: both below; 1 and 2: either above. Let Y=x+y and Z=1-x+z.
    g=Q(3,4<<m);t=Q(5,3)
    (l,h),(r,R),(s,S)=rows
    if mode=='design':
        L=[(l,True)];H=[(h,h==1)]
        if case==0:H.append((t-g-r,True));L.append((1+s-t+g,True))
        if case==1:L.append((t+g-R,R==1))
        if case==2:H.append((1+S-t-g,S==1))
        return valid(L,H)
    L=[(s,True)];H=[(S,S==1)]
    for i,(a,b)in enumerate(((l,h),(r,R)),1):
        low=[(2*a,True)];high=[(2*b,b==1)]
        if case==0:high.append((t-g,True))
        if case==i:low.append((t+g,True))
        if not valid(low,high):return False
        if i==1:L.extend((x-1,u)for x,u in low);H.extend(high)
        else:L.extend((1-x,u)for x,u in high);H.extend((2-x,u)for x,u in low)
    return valid(L,H)
def verify_cost(m,mode):
    n=2*m if mode=='design' else m+1
    @lru_cache(None)
    def mixed(T):
        rows=[cell(w)for w in T]
        return possible(rows,mode,m,0)and (possible(rows,mode,m,1)or possible(rows,mode,m,2))
    @lru_cache(None)
    def win(T,k):
        if not mixed(T):return True
        if not k:return False
        return any(all(win((*T[:i],T[i]+b,*T[i+1:]),k-1)for b in '01')for i in range(3))
    empt=('','','')
    assert not win(empt,n-1)and win(empt,n)
    def walk(code,T):
        key=action(m,mode,'adaptive',code)
        names='xyz'if mode=='design'else 'abc'
        if key in names:
            i=names.index(key)
            for b in '01':walk(code+b,(*T[:i],T[i]+b,*T[i+1:]))
        else:
            q=[cell(w)for w in T]
            assert not possible(q,mode,m,0)or key=='pass'
            assert not(possible(q,mode,m,1)or possible(q,mode,m,2))or key=='reject'
    walk('',empt)
    print('Fourier projection minimax',mode,m,n,'tested cells',mixed.cache_info().currsize)
def run():
    replay();V=crosscheck()
    Path('Adversary47.json').write_text(json.dumps(V,default=str,indent=1)+'\n')
    print('two-query policies refuted',len(V))
    for m in (3,4,5):
        for mode in ('design','poles'):verify_cost(m,mode)
if __name__=='__main__':run()
