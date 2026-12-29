"""One additional structural attempt per requested degree; not an exhaustive search."""
from Blend61 import *
def propose(q):
    n=q+2;F,_=rails(q)
    for m in range(3,n+1):
        F|={(i,n-m) for i in chain(m)[1:-1]}
        F|={(n-i,m) for i in chain(m)[1:-1]}
    S=sorted((n+1)*i+j for i,j in F)
    assert len(S)==price(q)[0]
    return S
if __name__=='__main__':
    for w in sys.argv[1:]:
        q=int(w);S=propose(q)
        g=make(q,S,cap=12 if q==5 else 13,precut=q>=6)
        if g:(root/f'extra{q}.json').write_text(json.dumps(g,default=str,separators=(',',':')),encoding='ascii')
