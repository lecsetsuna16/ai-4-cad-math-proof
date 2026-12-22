"""Exact evaluation helpers for the offline audit; no inference interface."""
from fractions import Fraction as F
from collections import defaultdict
from math import comb
def coeff(geo,a):
 u,v=[F(x,65536)for x in a]
 for box,T in geo['charts']:
  l,r,b,t=map(F,box)
  if not(l<=u<=r and b<=v<=t):continue
  x,y=(u-l)/(r-l),(v-b)/(t-b)
  f=defaultdict(F);m,n=len(T)-1,len(T[0])-1
  for i,line in enumerate(T):
   for j,row in enumerate(line):
    a=x**i*(1-x)**(m-i)*y**j*(1-y)**(n-j)
    for k,s in row:f[k]+=a*s
  s=sum(f.values())
  return {k:q/s for k,q in f.items()if q}
 raise ValueError('outside patch')
def decoded(j):return [[F(x,j['unit'])for x in p]for p in j['X']],[F(x[1],j['wscale'])for x in j['w']]
def at(P,W,f):
 D=sum(x*W[k]for k,x in f.items());assert D>0
 return [sum(x*W[k]*P[k][a]for k,x in f.items())/D for a in range(3)]
def minus(X,Y):return [x-y for x,y in zip(X,Y)]
def mag(x):return sum(t*t for t in x)
def nm(x):return [round(t*1000000)for t in x]
def solve(A,b):
 n=len(b);M=[list(x)+[t]for x,t in zip(A,b)]
 for i in range(n):
  p=next((j for j in range(i,n)if M[j][i]),None)
  if p is None:raise ZeroDivisionError
  M[i],M[p]=M[p],M[i];m=M[i][i];M[i]=[x/m for x in M[i]]
  for j in range(n):
   if j!=i:M[j]=[t-M[j][i]*s for s,t in zip(M[i],M[j])]
 return [r[-1]for r in M]
def deletion(j,g,keep,target,edge=F(99999,100000)):
 # A genuine shifted original. One row of poles absorbs the remaining exact report.
 P,W=decoded(j);T=F(j['t'],1000)
 W=[a if a==1 else a+edge/j['wscale'] for a in W]
 a,y,_=keep;B=coeff(g,a);den=sum(x*W[i]for i,x in B.items())
 Z=at(P,decoded(j)[1],B)
 V=minus(at(P,W,B),Z)
 far=[k%5>=2 if a[1]<32768 else k%5<=2 for k in range(len(W))]
 f=sum(x*W[i]for i,x in B.items()if far[i])/den
 d=[F(-75599,100000),F(-37798,100000),F(0)]
 p=[(F(z,10**6)-v-T*b*f)/(T*(1-f))for z,v,b in zip(y,V,d)]
 S=[[x+T*u for x,u in zip(q,d if far[i]else p)]for i,q in enumerate(P)]
 return S,W
def common_spot(j,g,keep):
 # All but one pole receive the same vector in units of tolerance.
 Q,W=decoded(j);a,q,_=keep
 T=F(j['t'],1000)
 H=[u if u==1 else u+F(99999,100000*j['wscale'])for u in W]
 f=coeff(g,a);k=1 if a[1]<32768 else 3
 mass=f[k]*H[k]/sum(u*H[l]for l,u in f.items())
 e=[F(-37798,100000),F(-75599,100000),F(0)]
 b=minus(at(Q,H,f),at(Q,W,f))
 p=[(F(v,10**6)/T-u/T-(1-mass)*z)/mass for v,u,z in zip(q,b,e)]
 Z=[[x+T*dx for x,dx in zip(m,p if i==k else e)]for i,m in enumerate(Q)]
 return Z,H
