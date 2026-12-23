"""R33 critical value. No imports from either R33 program or review.
Use exact vertex envelopes and closed cell strips. Run in this folder."""
from fractions import Fraction as F
from itertools import product,combinations_with_replacement
from math import gcd,lcm
from pathlib import Path
import json
if not __debug__: raise RuntimeError("Do not disable assertions")
def read(name):
    return json.loads(Path(name).read_text(encoding='utf-8'),parse_int=F,object_hook=convert)
def conv(v):
    return F(v) if isinstance(v,str) else list(map(conv,v)) if isinstance(v,list) else v
def convert(d):
    return {k:conv(v) for k,v in d.items()}
D=read('Dev33.json')[0]
g=D['gamma']; w=D['nuisance']; b=F(19,4); h=F(1,2)
r=D['rho_um']/100000; pad=r+D['reserve_um']/100000
a0,a1=F('0.253776'),F('0.253777')
def legal(addr):
    x,y=(F(k,16) for k in addr)
    if min(x,1-x,y,1-y)<=pad: return False
    if x+pad>=F(1,20) and x-pad<=F(3,16) and y-pad<=F(3,16):return False
    if min(x,y)+pad>=F(3,4):return False
    return all(sum(max(0,abs(a-c)-pad)**2 for a,c in zip((x,y),(o,h)))>D['R']**2 for o in D['circle_x'])
def row(x,y):
    den=1+y*D['W_y'];assert den>=1
    p=max(F(0),1-x/D['crest'])**2
    t=[b+p/4,p,F(0),F(0),F(0)]
    count=int(p>0)
    for c,d,A,E in D['pieces']:
        if abs(x-c)>=d:continue
        count+=1
        z=(1-((x-c)/d)**2)**2
        t[0]-=z*b
        for i in range(5):t[i]+=z*(A[i]+E[i]*(2*y-1)/den)
    assert count<=1
    return tuple(t)
def value(m,s,u,v):
    return m[0]+m[1]*s+m[2]*u+m[3]*v+m[4]*u*v
def box(addr):
    x,y=(F(k,16) for k in addr)
    X={x-r,x+r}
    knots=[D['crest']]+[c+j*d for c,d,A,E in D['pieces'] for j in (-1,0,1)]
    X.update(t for t in knots if abs(x-t)<=r)
    return set(row(i,j) for i in X for j in (y-r,y+r))
Q={p:box(p) for p in product(range(1,16),repeat=2) if legal(p)}
L,M,R=(3,4),(9,2),(13,2)
def codes(p,z,e):
    vals=[value(m,*z) for m in Q[p]]
    return set(range(round(min(vals)-e),round(max(vals)+e)+1))
def common(points,pair,e):
    return [sorted(codes(p,pair[0],e)&codes(p,pair[1],e)) for p in points]
def audit():
    assert len(Q)==174 and r==F(1,1000) and pad==F(11,1000) and g==F(3,20)
    d=D['s_limit']
    assert D['crest']<min(c-t for c,t,*_ in D['pieces'])
    assert all(x[0]+x[1]<y[0]-y[1] for x,y in zip(sorted(D['pieces']),sorted(D['pieces'])[1:]))
    for s,u,v,y in product((-d,d),(-w,w),(-w,w),(F(0),F(1))):
        assert value(row(0,y),s,u,v)==5+s and b<5+s
        for c,*_ in D['pieces']: assert abs(value(row(c,y),s,u,v))<5+s
    Z=read('Obstacles33.json')['origins'];assert len(Z)==19
    for i in range(3):
        pair=[]
        for s in (-g,g):
            t=4*s;k=2*t/(1-t/32)
            pair.append([s,*[(-t,-k),(-t,t),(k,t)][i]])
        Z.append(pair)
    masks=dict.fromkeys(Q,0)
    for j,pair in enumerate(Z):
        assert [v[0] for v in pair]==[-g,g] and max(abs(t) for x in pair for t in x[1:])<=w
        for p,ans in zip(Q,common(Q,pair,a0)):
            if ans:masks[p]|=1<<j
    bad=[];n=0
    for x,y,z in combinations_with_replacement(Q,3):
        n+=1
        if not (masks[x]&masks[y]&masks[z]):bad.append([x,y,z])
    assert n==893200 and bad==[[L,(9,j),R]for j in range(2,6)]
    low,high=([s,-1,-F(53,50)] for s in (-g,g))
    for tri in bad[1:]:
        assert all(k in a for k,a in zip([1,2,3],common(tri,[low,high],a0)))
    assert all(k in codes(q,high,a0) for q,k in zip(bad[0],[1,2,3]))
    return {'addresses':len(Q),'triples':n,'covered':n-len(bad),'rest':bad,'high':high}
def checksigns():
    for p in (L,M,R,(9,3),(9,1)):
        for m in Q[p]:
            assert m[1]>0
            if p==L:assert m[2]>0 and m[3]==m[4]==0
            elif p==R:assert m[3]<0 and m[2]==m[4]==0
            else:
                for t in [-w,w]: assert m[2]+m[4]*t<0<m[3]+m[4]*t
# Enclose t capable of a specific code by the union over extreme location
# functions; require both min<=k+1/2+e and max>=k-1/2-e.
def outer(p,s,e):
    j=2 if p==L else 3
    cuts=[value(m,s,u,u) for m in Q[p] for u in [-w,w]]
    assert min(cuts)-e>-h and max(cuts)+e<4+h
    ans={}
    for k in range(round(min(cuts)-e)-1,round(max(cuts)+e)+2):
        inv=[sorted([(k+sg*(h+e)-m[0]-m[1]*s)/m[j] for sg in (-1,1)]) for m in Q[p]]
        lo=max(-w,min(a for a,b in inv));hi=min(w,max(b for a,b in inv))
        if lo<=hi:ans[k]=(lo,hi)
    return ans
def sums(e,dynamic=False):
    rows=[];amb=[]
    for s in [-g,g]:
        for (l,I),(n,J) in product(outer(L,s,e).items(),outer(R,s,e).items()):
            p=((9,3) if l==n==1 else (9,1)) if dynamic else M
            if dynamic and (0 in (l,n) or 4 in (l,n)):
                assert 0 in (l,n) if s<0 else 4 in (l,n)
                continue
            vals=[value(m,s,x,y) for m,x,y in product(Q[p],I,J)]
            # ceil(min-e-.5), floor(max+e+.5)
            lf=-((e+h-min(vals))//1);rt=(max(vals)+e+h)//1
            rows.append((s,l,n,lf,rt))
            if s<0 and l+rt+n>=6 or s>0 and l+lf+n<=5:amb.append(rows[-1])
    return rows,amb
def root():
    def cut(p,k,j):
        curves=[((k-h-m[0]+m[1]*g)/m[j],-1/m[j]) for m in Q[p]]
        def winner(a):
            return all((a[0]+t*a[1]-c[0]-t*c[1])*(1 if j==2 else -1)<=0 for c in curves for t in (a0,a1))
        selected={v for v in curves if winner(v)}
        assert len(selected)==1
        a,=selected
        assert all(-w<a[0]+e*a[1]<w for e in (a0,a1))
        return a
    u,t=cut(L,1,2);v,d=cut(R,3,3)
    assert t<0<d
    def poly(m):
        return (m[4]*t*d,1+m[2]*t+m[3]*d+m[4]*(u*d+v*t),value(m,-g,u,v)-3*h)
    def ev(co,x):return co[2]+x*(co[1]+x*co[0])
    allp={poly(m) for m in Q[M]}
    for co in allp:assert all(2*co[0]*x+co[1]>0 for x in (a0,a1)) and ev(co,a0)<0
    c,=[co for co in allp if ev(co,a1)>=0]
    assert ev(c,a1)>0
    l=lcm(*(a.denominator for a in c));z=[int(a*l) for a in c];coeff=[a//gcd(*z) for a in z]
    lo,hi=a0,a1
    for _ in range(80):
        e=(lo+hi)/2
        if ev(c,e)>0:hi=e
        else:lo=e
    g0=lo*10**21//1
    assert ev(c,F(g0,10**21))<0<ev(c,F(g0+1,10**21))
    return dict(U=[u,t],V=[v,d],polynomial=coeff,bounds_nm_times_1e18=[g0,g0+1])
def main():
    out=audit();checksigns()
    out.update(root())
    out['closed'],out['exceptions']=sums(a1)
    assert len(out['exceptions'])==1 and out['exceptions'][0][:3]==(-g,1,3) and out['exceptions'][0][-1]==2
    assert sums(a0)[1]==[] and sums(F('0.257'),True)[1]==[]
    print({k:v for k,v in out.items() if k!='closed'})
    Path('Critical34.json').write_text(json.dumps(out,indent=1,default=str))
if __name__=='__main__':main()
