"""Specialized sufficient search. Independent of the sign-mask catalogue.
Scan signed scalar directions on an unquantized sum of homogeneous numerators.
If that fails, try a zero-code witness on two predetermined sections."""
from Panel36 import *
from time import perf_counter
def direction(d,ids,proof):
    g=d['g'];r=Q(d['rho_um'],d['size_um']);n=len(ids)
    if not n:return None
    best=None
    for signs in product((-1,1),repeat=n):
        if sum(signs)<=0:continue
        V=tuple(add(*(scale(proof[j]['A'][l],z) for j,z in zip(ids,signs)))for l in range(2))
        low=[];high=[]
        for x,y in product((-1,1),repeat=2):
            p=add((Z,sum(signs)),scale(V[0],x),scale(V[1],y))
            low.extend(bern(p,-O,-g));high.extend(bern(p,g,O))
        loss=sum(H+d['eta']+(r*r+1-proof[j]['den'])*proof[j]['ratio'] for j in ids)
        L=max(low)+loss;U=min(high)-loss
        if L<U and (best is None or best['gap']<U-L):
            best=dict(coeff=signs,lo=L,hi=U,gap=U-L,loss=loss)
    return best
def zeros(P,cert,ids,g):
    pair=[]
    for sig in (-1,1):
        for a in [g,O]:
            s=sig*a;rows=P.copy()
            for j in ids:
                A=cert[j]['A']
                for z in (1,-1):
                    rows.append(row([scale(v,z)for v in A],(-z*s,)))
            t=rational(specialize(rows,s))
            if t is not None:
                pair.append([s,t]);break
        else:return None
    return pair
def fast(d):
    P,B,A,C=build(d)
    ans=[];select=None
    for l in range(1,len(A)+1):
        for ids in combinations(A,l):
            dual=direction(d,ids,C)
            if dual:
                if select is None:select=ids
                ans.append(dict(ids=ids,proof=dual))
            else:ans.append(dict(ids=ids,obstruction=zeros(P,C,ids,d['g'])))
    proved3=bool(select and len(select)==3 and all(a.get('obstruction') for a in ans if len(a['ids'])<=2))
    return dict(legal=A,choice=select,exact_three=proved3,tests=ans)
def verdict(D,k):
    T=next(a for a in D['tests'] if a['ids']==D['choice'])['proof']
    score=sum(b*i for b,i in zip(k,T['coeff'],strict=True))
    return 'pass' if score<=T['lo'] else 'reject' if score>=T['hi'] else 'incompatible'
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--use':
        print(verdict(read('Short36.json'),list(map(int,sys.argv[2:]))))
    else:
        d=read(sys.argv[1] if len(sys.argv)>1 else 'Panel36.json');s=fast(d);save('Short36.json',s)
        print('legal',s['legal'],'selected',s['choice'],'exact3',s['exact_three'])
        for t in s['tests']:print(t['ids'],t.get('proof') or ('common-zero' if t['obstruction'] else 'open'))
