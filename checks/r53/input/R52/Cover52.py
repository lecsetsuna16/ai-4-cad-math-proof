"""Four independent native coordinates. Integer homogeneous subdivision and auditable directional leaves."""
from fractions import Fraction as F
from math import gcd,lcm
from itertools import product
from collections import Counter
from time import perf_counter
from functools import lru_cache
axis=[(1,0,0),(0,1,0),(0,0,1)]
rays=axis+[d for d in product([0,1,-1],repeat=3) if sum(x!=0 for x in d)>1 and next(k for k in d if k)==1]
# Four further directions per coordinate plane. No point-on-surface predictor.
rays+=list(dict.fromkeys(d for d in product([0,1,-1,2,-2],repeat=3)
                   if sorted(map(abs,d))==[0,1,2] and next(k for k in d if k)>0))
def root(f):
    p,q=f['deg'];L=lcm(*(F(a).denominator for row in f['H'] for a in row))
    H=[tuple(int(F(x)*L) for x in t) for t in f['H']]
    assert min(x[3] for x in H)>0 and len(H)==(p+1)*(q+1)
    return [H[i:i+q+1] for i in range(0,len(H),q+1)]
def half(P):
    a=[];b=[]
    while P:
        mul=1<<(len(P)-1)
        a.append(tuple(z*mul for z in P[0]));b.append(tuple(z*mul for z in P[-1]))
        P=[(w+x,i+j,g+h,k+l) for (w,i,g,k),(x,j,h,l) in zip(P,P[1:])]
    return a,b[::-1]
def children(H):
    C=[]
    for m in zip(*(half(u) for u in zip(*H))):
        C.extend(zip(*(half(p) for p in zip(*m))))
    return C
def square(a,b):return (0 if a<=0<=b else min(a*a,b*b),max(a*a,b*b))
def radiusrange(pos,I,J,w):
    def xy(i,j):
        if pos:return F(3*i-w,i+w),F(2*j-w,w)
        return F(2*i-w,w),F(3*j-2*w,2*w-j)
    (a,b),(c,d)=xy(I,J),xy(I+1,J+1)
    return tuple(x+y for x,y in zip(square(a,c),square(b,d)))
def region(path):
    i=j=0
    for x in path:i=2*i+int(x)//2;j=2*j+int(x)%2
    return i,j,1<<len(path)
class Block:
    def __init__(self,H,path,pos,ri,ro):
        self.H=H;self.A=sum([list(k) for k in H],[]);self.ranges={}
        a,b=radiusrange(pos,*region(path))
        self.out=b<ri*ri or a>ro*ro
    def span(self,k):
        if k not in self.ranges:
            i,j,l=rays[k]
            m=M=0;r=s=1
            for t,(x,y,z,w) in enumerate(self.A):
                a=i*x+j*y+l*z
                if not t or a*r<m*w:m,r=a,w
                if not t or a*s>M*w:M,s=a,w
            self.ranges[k]=((m,r),(M,s))
        return self.ranges[k]
def solve(g,delta=F(1,25),maxdepth=8,numdirs=13,trim=True):
    f=[root(g['faces'][n]) for n in ['north','south']]
    ri=F(g['trim']['inner']);ro=F(g['trim']['outer'])
    @lru_cache(None)
    def pieces(k,s):return children(get(k,s).H)
    @lru_cache(None)
    def get(k,s):
        H=f[k] if not s else pieces(k,s[:-1])[int(s[-1])]
        return Block(H,s,k==0,ri,ro)
    codes=[];labels=Counter();un=[];cap=None;N=0;deep=0;test=0;end=None
    dd=delta**2;den=dd.denominator;num=dd.numerator
    def go(a,b):
        nonlocal cap,N,deep,test,end
        N+=1;deep=max(deep,len(a)+len(b))
        u=get(0,a);v=get(1,b)
        if trim and (u.out or v.out):
            codes.append('x' if u.out else 'y');labels['trim']+=1;return
        for k,d in enumerate(rays[:numdirs]):
            test+=1
            l,r=u.span(k);s,t=v.span(k)
            for i,((p,q),(m,n)) in enumerate([(l,t),(s,r)]):
                c=p*n-q*m
                if c<=0:continue
                R=c*c;T=(q*n)**2*sum(h*h for h in d)
                if R*den>num*T:
                    codes.append(chr(65+2*k+i));labels['axis' if k<3 else 'tilt']+=1
                    if cap is None or R*cap.denominator<T*cap.numerator:cap=F(R,T);end=[a,b,d,i]
                    return
        if len(b)>=maxdepth:
            codes.append('?');labels['unresolved']+=1;un.append((a,b));return
        codes.append('.')
        for c in '0123':
            if len(a)==len(b):go(a+c,b)
            else:go(a,b+c)
    go('','')
    ans=dict(directions=rays[:numdirs],delta=delta,order='N,S alternately; digit=2*u+v; preorder',
       tree=''.join(codes),trim=trim,visits=N,unique=get.cache_info().currsize,axes_tried=test,
       max_total=deep,limit=maxdepth,leaves=dict(labels),unresolved=un,certified2=None if un else cap,
       last_margin_cell=end)
    get.cache_clear();pieces.cache_clear()
    return ans
if __name__=='__main__':
    from Shell52 import build
    g=build()
    for n in [3,13]:
        t=perf_counter();r=solve(g,numdirs=n)
        print(n,perf_counter()-t,r['visits'],r['unique'],r['leaves'],r['max_total'],float(r['certified2'] or 0)**.5,r['last_margin_cell'])
