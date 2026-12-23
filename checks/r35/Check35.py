"""Independent geometry and decision checker. No search imports.
Optional full recheck uses the independent integer FM routine."""
from math import isqrt
from fractions import Fraction as Q
from itertools import product,combinations
from pathlib import Path
import json,sys,gzip,ast
if not __debug__:raise RuntimeError('No -O')
def read(f):
    def cast(x):
        if isinstance(x,list):return tuple(map(cast,x))
        if isinstance(x,dict):return {k:cast(v) for k,v in x.items()}
        if isinstance(x,str):
            try:return Q(x)
            except ValueError:return x
        return x
    return cast(json.loads(Path(f+'.json').read_text(encoding='utf8')))
h=Q(1,2)
def even(x):
    n,r=divmod(x.numerator,x.denominator)
    return n+int(2*r>x.denominator or 2*r==x.denominator and n%2)
def val(row,s,t):
    a,b,c,u,v,w=row
    return a+s*(b+s*c)+u*t[0]+v*t[1]+w*t[2]
def legal(d,t):
    return max(map(abs,t))<=1 and max(t)-min(t)<=d['pair'] and abs(sum(x*y for x,y in zip(t,d['plane'])))<=d['width']
from functools import lru_cache
@lru_cache(None)
def amp(y):
    return (3+8*y-4*y**2)/(4+4*y)
def get(d):
    assert d['mesh']==4 and d['tau']==5 and d['interval']==(-1,1)
    assert d['pair']==Q(3,2) and d['gap']==Q(3,5) and 0<d['scale']<=1
    rho=Q(d['rho_um'],d['length_um']);pad=rho+Q(d['guard_um'],d['length_um'])
    cx,cy,r=d['circle'];a,b=d['cut'];R=dict(d['features'])
    assert 0<r<min(cx,cy,1-cx,1-cy)
    assert rho<=d['flat']<d['halfwidth']<=Q(1,16)-rho
    assert 0<d['cap']<=Q(1,16)-rho
    assert min(R)/Q(16)-d['halfwidth']>=d['cap']
    assert all(abs(i-j)/Q(16)>=2*d['halfwidth'] for i,j in combinations(R,2))
    for row in R.values():
        z,l,c,*n=row
        assert z==2 and l==1 and 0<=c<=Q(1,2)
        assert tuple(n) in ((1,-1,0),(0,1,-1)) or n[1]==0 and n[2]==1 and -Q(9,8)<=n[0]<=-1
        # |a.t| <= 3/2 + 1/8 over the difference prior. Thus the
        # deviation never reaches the crest, including all cut cells.
        assert z+c+Q(13,8)<5 and z-l-Q(13,8)>-4
    out={}
    for i,j in product(range(1,16),repeat=2):
        x,y=Q(i,16),Q(j,16)
        if min(x,y,1-x,1-y)<=pad:continue
        if x+pad>=a and y+pad>=b:continue
        near=min(x+pad,max(x-pad,cx)),min(y+pad,max(y-pad,cy))
        if (cx-near[0])**2+(cy-near[1])**2<=r*r:continue
        gains=[amp(t)*d['scale']for t in [y-rho,y+rho,max(y-rho,min(y+rho,h))]]
        out[i,j]=(R.get(i,(0,)*6),min(gains),max(gains))
    return out
def typ(row):
    if row[0]==0:return 0
    if row[3]==1:return 1
    if row[4]==1:return 2
    return 3
def anchor(r,z,s):
    a,b=typ(r),typ(z);H=s+r[2]*s*s
    if not a:return anchor(z,z,s) if b else (0,0,0)
    if not b or a==b:
        return [(0,0,0),(-s,0,0),(0,-s,r[2]*s*s),(0,0,-s)][a]
    if a>b:return anchor(z,r,s)
    if (a,b)==(1,2):return (-s,0,s+z[2]*s*s)
    if (a,b)==(1,3):return (0,s,-s)
    return (-s/z[3],-H,0)
def common(d,M):
    # ordered pairs, including repeated addresses. First reply independent
    # of second address. Identical nominal values on the full two-step path.
    R={Q_:t[0]for Q_,t in M.items()}
    trials={}
    for r,z in product(sorted(set(R.values())),repeat=2):
        rows=[]
        for s in (-d['gap'],d['gap']):
            t=anchor(r,z,s)
            assert legal(d,t)
            assert val(r,s,t)==r[0]
            rows.append((s,t,val(r,s,t),val(z,s,t)))
        assert rows[0][2:]==rows[1][2:]
        trials[r,z]=rows
    @lru_cache(None)
    def response(j,x):
        return even(x*amp(Q(j,16))*d['scale'])
    n=0
    for A,B in product(M,repeat=2):
        r,z=R[A],R[B];V=trials[r,z]
        for (i,j),idx in ((A,2),(B,3)):
            assert response(j,V[0][idx])==response(j,V[1][idx])
        n+=1
    return n
def upper(d,M,c):
    rows=[M[q] for q in c['points']]
    assert [typ(x[0])for x in rows]==[1,2,3]
    assert rows[1][0][2]==Q(1,4) and rows[2][0][3]==-Q(25,24)
    assert rows[0][0][2]==rows[2][0][2]==0
    # Slightly looser than the chooser. Global |r|<5 is enough.
    error=0
    for (r,l,t),factor in zip(rows,c['factors']):
        assert factor*(l+t)==2
        error+=factor*(h+d['eta_um']+5*(t-l)/2)
    g=d['gap']
    assert 6-3*g+g*g/4+Q(1,24)+error<6<6+3*g+g*g/4-Q(1,24)-error
    return error
def witness(d,M,P,rec):
    for z in rec['origins']:
        t=z['t'];s=z['s'];assert legal(d,t) and -1<=s<=1
        for p,n,(raw,alpha,err,k) in zip(P,rec['k'],z['readings'],strict=True):
            r,l,h0=M[p]
            assert l<=alpha<=h0 and abs(err)<=d['eta_um']
            assert raw==val(r,s,t) and k==n==even(alpha*raw+err)
def check():
    d=read('Public35');V=read('Trials35');assert d['base']==read('Sheet35')
    assert all(V['base'][k]==q for k,q in read('Choice35').items())
    for k in ('base','symmetric','shifted','error','scale','reg'):
        M=get(d[k]);cnt=common(d[k],M)
        if V[k]['choice']:upper(d[k],M,V[k]['choice'])
        print('matched lower paths',k,cnt)
    gap=Q(3,5)
    for k in ('left','touch','right'):upper(d[k],get(d[k]),V[k]['choice'])
    for k in ('base','symmetric'):
        M=get(d[k]);p=d[k];x=(1,0,0);y=(0,0,-gap)
        assert legal(p,x) and legal(p,y) and not legal(p,(1,0,-gap))
        # Nominal three actions, common first 2, both labels for every pair.
        for s in (-gap,gap):
            h0=s+s*s/4
            Z=[(-s,0,h0),(Q(24,25)*s,-h0,0),(0,s,-s)]
            r=[M[q][0]for q in [(3,8),(9,8),(13,8)]]
            for t,ids in zip(Z,((0,1),(1,2),(0,2))):
                assert legal(p,t) and all(val(r[i],s,t)==2 for i in ids)
    assert 3*gap-gap*gap/4-Q(1,24)-3*Q(11,20)==Q(11,600)
    coarse=d['coarse']
    for (i,j),(f,l,t) in get(coarse).items():
        for s in [-gap,gap]:
            y=amp(Q(j,16))*val(f,s,(0,0,0));r=f[0]
            assert even(y+max(-coarse['eta_um'],min(r-y,coarse['eta_um'])))==r
    C=read('Sources35')
    for k in ['touch','left']:witness(d[k],get(d[k]),V[k]['choice']['points'],C[k])
    a=C['different-address'];witness(d['base'],get(d['base']),a['points'],a['evidence'])
    # Positive and negative edges for the sharp analytic slit.
    for w in (Q(359,400),Q(9,10)):
        for s in (-Q(1,8),Q(1,8)):
            t=(-s-w/2-s*s/8,0,s-w/2+s*s/8)
            assert abs(t[0]-2*t[1]+t[2])<=w and max(t)-min(t)<=Q(3,2) and max(map(abs,t))<=1
            ans=[even(val(M[p][0],s,t)+z) for p,z in zip([(3,8),(9,8),(13,8)],(-Q(1,20),Q(1,20),0))]
            assert ans==[1,3,2]
    print('PASS complete physical witnesses, area envelopes and coarse impossibility')
def complete():
    from Eliminate35 import recheck
    d=read('Public35');v=read('Trials35')
    for k in ('base','symmetric','left','touch','right'):
        M=get(d[k]);c=v[k]['choice']
        positions=[M[q][1:]for q in c['points']]
        recheck('sheet-'+k,d[k]['plane'],d[k]['width'],positions)
    post=read('Post35')
    for k,same in [('base',False),('error',False),('scale',False),('error',True)]:
        M=get(d[k]);p=v['base']['choice']['points'] if same else post[k]['chosen']
        if not same:assert list(p)==[(1,8),(3,8),(5,8)]
        else: assert list(p)==[(3,8),(9,8),(13,8)]
        Y=recheck(k,d[k]['plane'],d[k]['width'],[M[q][1:]for q in p],
          order=None if same else [((0,1,-1),Q(9,20)),((1,-1,0),0),((-Q(9,8),0,1),0)],
          e=h+d[k]['eta_um'],just=True)
        import re
        # Containment of low/high tails via algebraic endpoint enclosures.
        def edge(x):
            if not x.startswith('r'):return Q(x),Q(x)
            a,b,c,f=map(int,x[2:-1].split(','))
            m=10**12;j=isqrt((b*b-4*a*c)*m*m)
            u=Q(-b*m+f*j,2*a*m);v=u+Q(f,2*a*m)
            return min(u,v),max(u,v)
        found={}
        for code,full in Y.items():
            assert len(full)==1
            t=full[0]
            low,high=re.fullmatch(r'(r\(.*?\)|[^,]+),(r\(.*?\)|.+)',t[1:-1]).groups()
            x,y=edge(low);z,w=edge(high);g=d[k]['gap']
            assert not x<-g<y and not z<g<w
            pos=x<-g or x==-g and t[0]=='['
            neg=w>g or w==g and t[-1]==']'
            assert not(pos and neg)
            if pos or neg:found[code]='pass' if pos else 'reject'
        assert found==read('Same35' if same else 'Decoder35-'+k)
        if same:
            assert all(('pass' if sum(ast.literal_eval(t))<=6 else 'reject')==r for t,r in found.items())
            z=(-Q(3,25),-Q(3,20),-Q(9,100))
            assert legal(d[k],z)
            assert [even(val(M[a][0],-g,z)+Q(7,100))for a in p]==[2]*3
        print('PASS all exact codes for decoder',k,len(found))
if __name__=='__main__':
    check()
    if '--full' in sys.argv:complete()
