"""Exact tensor-product positive-weight templates. Four integer channels:
D, D*U, D*V, D*U*V. Patches are joined at identical boundary controls.
Reconstruction is symbolic in x,y. The exporter never reads these parameters."""
from Maps26 import *
from math import lcm,gcd
import json
def add(*terms):
 A={}
 for pol in terms:
  for e,u in pol.items():A[e]=A.get(e,0)+u
 return {e:u for e,u in A.items()if u}
def mul(A,B):
 R={}
 for (i,j),x in A.items():
  for (r,t),y in B.items():
   e=(i+r,j+t);R[e]=R.get(e,0)+x*y
 return {e:u for e,u in R.items()if u}
def c(d):return {(0,0):Q(d)}
def scale(A,k):return {a:b*k for a,b in A.items()if b*k}
one=c(1);X={(1,0):Q(1)};Y={(0,1):Q(1)}
def control(A,i,j):
 return sum((v*Q(comb(i,r)*comb(j,s),comb(6,r)*comb(7,s))
             for (r,s),v in A.items()if r<=i and s<=j),Q(0))
def build(T):
 u=[Q(0),Q(1,32),Q(31,32),Q(1)]
 v=[Q(0),Q(T.C,T.N),Q(T.N-T.C,T.N),Q(1)]if T.gray else [Q(0),Q(1)]
 R={}
 for hu in range(3):
  for hv in range(len(v)-1):
   A,B=u[hu:hu+2];l,h=v[hv:hv+2]
   def eval_t(a,b):return T.signal(min(u[2],max(u[1],a)),b)
   t0=eval_t(A,l);t1=eval_t(B,l);t2=eval_t(A,h);t3=eval_t(B,h)
   assert t3+t0==t2+t1 and min(t0,t1,t2,t3)>0
   t=add(c(t0),scale(X,t1-t0),scale(Y,t2-t0))
   V=add(c(l),scale(Y,h-l))
   powers=[one]
   for _ in range(6):powers.append(mul(powers[-1],t))
   D=add(*(scale(powers[k],comb(12,2*k)*Q(7,2)**(12-2*k))for k in range(7)))
   U=add(*(scale(powers[k],comb(12,2*k+1)*Q(7,2)**(11-2*k)*Q(5,2))for k in range(6)))
   if hu==0:U=mul(X,U)
   if hu==2:U=add(U,mul(X,add(D,scale(U,-1))))
   pol=[D,U,mul(V,D),mul(V,U)]
   assert all(r<=6 and s<=7 for A0 in pol for r,s in A0)
   for i in range(7):
    for j in range(8):
     pt=(6*hu+i,7*hv+j)
     vec=[control(F,i,j)for F in pol];assert vec[0]>0
     assert pt not in R or R[pt]==vec
     R[pt]=vec
 g=lcm(*(v.denominator for a in R.values() for v in a))
 Z=[[int(x*g)for x in R[t]]for t in sorted(R)]
 div=gcd(*(x for row in Z for x in row))
 Z=[[x//div for x in row]for row in Z]
 assert min(min(row)for row in Z)>=0
 width=max(x.bit_length()for row in Z for x in row)
 return dict(contract=T.policy,p=T.p,degree=[6,7],breaks=[u,v],shape=[19,7*(len(v)-1)+1],width=width,controls=Z)
def write_file():
 a=[build(Scalar(m))for m in ('promise','review')]
 for s in a:print(s['contract'],s['shape'],s['width'],'raw positive template bits',4*s['width']*len(s['controls']))
 (ROOT/'Nets-26.json').write_text(json.dumps(a,default=str,separators=(',',':'))+'\n',encoding='utf8')
if __name__=='__main__':write_file()
