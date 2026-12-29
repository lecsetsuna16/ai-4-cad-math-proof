"""Exact rational decoders. No decision labels. Actual input is one fixed list of control readings."""
from Chain62 import *
import sys
def local(m,S,x):
    """Positive representation of c(t) for a cubic elevated to degree m.
    S must be a valid common supporting chain. For smaller degrees every row is present."""
    x=Q(x);assert 0<=x<=1
    if m<=3:return {i:comb(m,i)*x**i*(1-x)**(m-i) for i in range(m+1)}
    if x==0:return {0:Q(1)}
    if x==1:return {m:Q(1)}
    r=1+(m-2)*x;V=m*(m-1)*x*(1-x)
    a,b=next((i,j) for i,j in zip(S[1:-1],S[2:-1]) if i<=r<=j)
    A=V*(b-r)/((b-a)*a*(m-a));B=V*(r-a)/((b-a)*b*(m-b))
    M=(m*x-a*A-b*B)/m
    d={a:A,b:B,m:M,0:1-A-B-M}
    assert min(d.values())>=0 and sum(d.values())==1
    return d
def select(q,mode='general'):
    if q<3:raise ValueError('q >= 3')
    if mode=='general':return tables(q)[1]
    if mode!='short' or q>7:raise ValueError('use general or short (q=3..7)')
    return json.loads((root/f'cover{q}.json').read_bytes())['S']
def weights(q,u,v,mode='general'):
    I=select(q,mode);n=q+3
    u,v=Q(u),Q(v)
    if min(u,v)<0 or max(u,v)>1:raise ValueError('point outside square')
    reverse=u+v>1
    if reverse:u,v=1-u,1-v
    mix={i:Q(0) for i in I}
    if mode=='general':
        x=u/(1-v) if v!=1 else Q(0)
        for j in range(n+1):
            m=n-j;w=comb(n,j)*v**j*(1-v)**m
            if w:
                for i,y in local(m,chain(m),x).items():
                    h=i*(n+1)+j
                    mix[(n+1)**2-1-h if reverse else h]+=y*w
    else:
        r=json.loads((root/f'cover{q}.json').read_bytes())['trees'][int(reverse)]
        p=[u,v,1-u-v]
        while isinstance(r,list):
            i,j=r[:2];s=Q(r[4]) if len(r)==5 else Q(1,2)
            a,b=p[i],p[j]
            if b*(1-s)>=s*a:
                p[i],p[j]=a/(1-s),b-s*a/(1-s);r=r[2]
            else:
                p[i],p[j]=a-(1-s)*b/s,b/s;r=r[3]
        row=iter(r['weights'])
        for i in range(n+1):
            for j in range(n-i+1):
                c=comb(n,i)*comb(n-i,j)*p[0]**i*p[1]**j*p[2]**(n-i-j)
                for k,h in next(row):mix[k]+=c*Q(h)
    assert min(mix.values())>=0 and sum(mix.values())==1
    return mix
def estimate(q,u,v,readings,mode='general'):
    W=weights(q,u,v,mode)
    return sum(w*Q(t) for w,t in zip(W.values(),readings,strict=True))
if __name__=='__main__':
    q=int(sys.argv[1]);mode='short' if '--short' in sys.argv else 'general'
    print('ordered rows',select(q,mode))
    if len(sys.argv)>=4:
        W=weights(q,sys.argv[2],sys.argv[3],mode)
        print('nonzero', {i:str(a) for i,a in W.items() if a})
