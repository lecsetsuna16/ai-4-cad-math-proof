"""Online 3-channel policy. Only reads initial intervals and bits already bought."""
from fractions import Fraction as F
from functools import lru_cache
from Front47 import margin,order
import sys
@lru_cache(None)
def budget(gamma):
    assert gamma>0
    b=0
    while F(margin(b)[4])>gamma:b+=1
    return b
def mask(words):
    if len(words)!=3 or any(set(w)-set('01')for w in words):raise ValueError('non-binary record')
    cells=[]
    for w in words:
        i=int('0'+w,2)
        cells.append((F(i,1<<len(w)),F(i+1,1<<len(w))))
    (x,X),(y,Y),(r,R)=cells
    def cap(a,b,c):return 16*(47+b)/((62+b+c)*(3-a))
    return cap(x,y,R),cap(X,Y,r)
def decide(gamma,trace=''):
    g=F(gamma)
    if g<=0:raise ValueError('positive margin required')
    if set(trace)-set('01'):raise ValueError('non-binary reply')
    w=['','','']
    for b in trace+'#':
        lo,hi=mask(w);good=lo<5-g;bad=hi>5+g
        out=dict(words=w.copy(),bounds=[str(lo),str(hi)])
        if not (good and bad):
            if b!='#':raise ValueError('received post-stop answer')
            return dict(out,status='pass' if good else 'reject' if bad else 'promise conflict')
        k=order([len(a) for a in w])
        if b=='#':return dict(out,status='mixed',next='hwr'[k])
        if b not in '01':raise ValueError('non-binary reply')
        w[k]+=b
def cli():
    if len(sys.argv)<2:raise SystemExit("usage: Receiver47.py positive_margin [bits] [--budget]")
    g=F(sys.argv[1]);w=[w for w in sys.argv[2:]if w!='--budget']
    if len(w)>1 or any(c not in '01'for a in w for c in a):raise ValueError('invalid arguments')
    print(decide(g,w[0] if w else ''))
    if '--budget'in sys.argv:print('root worst depth',budget(g))
if __name__=='__main__':cli()
