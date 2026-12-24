"""Receiver takes a public plan and measured codes only. Exact cells over both holes."""
from Select42 import *
import sys
def bern(v):
    B=[[F(x)for x in a]for a in v]
    def convert(Z):
        return [[l,2*c-(l+h)/2,h]for l,c,h in Z]
    return list(zip(*convert(zip(*convert(B)))))
def half(M):
    L=[];R=[]
    for a,b,c in M:
        z=(a+2*b+c)/4
        L.append([a,(a+b)/2,z]);R.append([z,(b+c)/2,c])
    return [list(zip(*t))for t in (L,R)]
def outside(B):
    x,y,z,h=B
    return any(max((u-a)**2+(v-a)**2 for u,v in product((x,y),(z,h)))<F(1,256)for a in (s/2,3*s/2))
def projective(k,b,sites,codes):
    n=k+3;assert len(codes)==len(sites)==n*n and all(14<=x<=31 for x in codes)
    A=[(F(i,2**b),F(j,2**b))for i,j in sites]
    assert all(in_domain(*p)for p in A)
    V=inv([row(q,k)for q in A]);coef=[sum(x*(c-25)/5 for x,c in zip(t,codes))for t in V]
    count=1+(k>0);todo=[]
    for i,j in product(range(count),repeat=2):
        X=[F(2*i+t,2*count)for t in range(3)];Y=[F(2*j+t,2*count)for t in range(3)]
        W=bern([[sum(x*v for x,v in zip(row((u,w),k),coef))*D(u,w)for w in Y]for u in X])
        todo.append(((X[0],X[2],Y[0],Y[2]),W,str(i)+str(j)))
    return todo
def decide(k,b,sites,codes):
    todo=projective(k,b,sites,codes);results=[]
    while todo:
        T,W,path=todo.pop();a,h,t,r=T
        if outside(T):results.append([path,'excluded']);continue
        if max(max(v)for v in W)<=0:results.append([path,'certified']);continue
        for i,j in product((0,2),repeat=2):
            p=[(a,h)[i//2],(t,r)[j//2]]
            if in_domain(*p)and W[i][j]>0:return dict(decision='reject',test_location=p)
        if len(path)>26:return dict(decision='check input')
        for i,B in enumerate(half(W)):
            for j,Y in enumerate(half(B)):
                l=[a,(a+h)/2,h];g=[t,(t+r)/2,r]
                todo.append(((l[j],l[j+1],g[i],g[i+1]),Y,path+str(2*j+i)))
    return dict(decision='pass',leaves=results)
def receive(k,b,codes,real=False):
    A=next(x for x in json.loads(Path('Plan42.json').read_bytes())if x['k']==k and x['b']==b)
    T=next(x for x in A['choices']if x['tag']==A['best'])
    assert F(T['C'])*(F(11,100)if real else F(1,5))<F(1,2)
    if len(codes)<len(T['sites']):return dict(next=T['sites'][len(codes)],depth=b)
    return decide(k,b,T['sites'],[F(c)*5 for c in codes] if real else codes)
if __name__=='__main__':
    real='--real'in sys.argv;args=[s for s in sys.argv[1:]if s!='--real']
    k,b=map(int,args[:2]);r=list(map(F if real else int,args[2:]))
    print(json.dumps(receive(k,b,r,real),default=str))
