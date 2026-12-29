"""Check an unobstructed oriented ray through a regular face point by projection plus adaptive boxes."""
from Atlas53 import *
from Topology53 import evalnet,curve
def seed(A):
    s,t=A.anchor
    box=(s.numerator//s.denominator,t.numerator//t.denominator)
    q=(s%1,t%1)
    B=A.evaluate(*box,*map(interval,q))
    h=A.point
    pt=tuple(map(interval,h))
    for k in range(3):
        a,b=(k+1)%3,(k+2)%3
        z=det((B[1][a],B[1][b]),(B[2][a],B[2][b]))
        sig=1 if z[0]>0 else -1 if z[1]<0 else 0
        if not sig:continue
        for sign in (sig*A.sense,-sig*A.sense):
            codes=[];D=[];cnt=0
            def go(c):
                nonlocal cnt
                cnt+=1
                if cnt>5000:return False
                i,j,n=c
                P,X,Y,z=A.box(c)
                if any(openbox((P[d],),(pt[d],)) for d in (a,b)) or (P[k][1]<pt[k][0] if sign>0 else P[k][0]>pt[k][1]):
                    codes.append('s');return True
                if i<=s*n<=i+1 and j<=t*n<=j+1:
                    def cut(V):return tuple(p if k!=j else zero for j,p in enumerate(V))
                    T=(None,cut(X),cut(Y),True)
                    hit=glue(T,T,0,0)
                    if hit:
                        codes.append('p');D.append(hit);return True
                if n>=128:return False
                codes.append('.')
                return all(go(v) for v in split(c))
            if all(go((i,j,1)) for i in range(A.wide) for j in range(A.tall)):
                return dict(s=s,t=t,point=h,axis=k,sign=sign,outward=sign*sig*A.sense>0,word=''.join(codes),directions=D)
    raise ValueError('orientation unverified')
def annulus(A,g,H):
    j=0;s=t=Q(1,2)
    pc=[next(e['pc'] for e in h if e['edge'].endswith(str(j))) for h in g['faces']['north']['loops'][::-1]]
    x,y=[[t for t in curve(p,s)] for p in pc]
    q=[(a+b)/2 for a,b in zip(x,y)]
    A.point=evalnet(dict(g['faces']['north'],H=H[0]),*q)
    A.sense=-1;A.anchor=(s,t)
    return seed(A)
if __name__=='__main__':
    for k in ['orig','Wire52-09.bin']:
        g,H=read(k);A=Atlas(g,H)
        r=annulus(A,g,H)
        print(k,r['axis'],r['sign'],r['outward'],len(r['word']))
