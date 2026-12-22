"""Precommitted one-chart designs. Units are nm. Only public constants live here."""
from fractions import Fraction as Q
from math import comb,ceil,isqrt
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
G=Q(1,10**7)
HALF=Q(1,2)
def rat(t,a=Q(7,2),d=12):
 # Rational approximation to 1/sqrt(t) with positive power coefficients.
 A=a.numerator;B=a.denominator;T=t.numerator*B**2;D=t.denominator
 w=[A**(d-2*j)*T**j*D**(d//2-j)for j in range(d//2+1)]
 return Q(B*sum(comb(d,2*j+1)*v for j,v in enumerate(w[:-1])),
          A*sum(comb(d,2*j)*v for j,v in enumerate(w)))
def blend(a,b,t):return a+(b-a)*t
def lattice(t,b):return t if not b else Q(round(t*(1<<b)),1<<b)
def affine_extend(u,v,L,H,F):
 if u<L:return u/L*F(L,v)
 if u>H:return 1-(1-u)/(1-H)*(1-F(H,v))
 return F(u,v)
class Scalar:
 name='scalar'
 def __init__(self,policy,p=None,guard=None):
  assert policy in ('review','promise')
  self.policy=policy;self.gray=policy=='review'
  self.p=p if p else (12 if self.gray else 11);self.N=N=1<<self.p
  self.a=N//32 if guard==None else guard;self.b=N-self.a
  self.C=N//2-2 if self.gray else N-2
  self.M=M=(self.b-self.a)*self.C;self.n=M//2
  assert M%2==0 and 0<self.a<self.b<N
  self.s=Q(26,10**9) if self.gray else Q(0)
  self.h=Q(7,M) if self.gray else (7+G*G)/(M-HALF)
 def index(self,k,plus=False):
  assert 1<=k<=self.M and (not plus or self.gray)
  i,j=divmod(self.M-k,self.C)
  return (i+self.a,self.N-j-1 if plus else j+1)
 def signal(self,u,v):
  i,j=u*self.N,v*self.N;C=self.C
  if not self.gray:return 9+((self.b-i)*C+1-j)*self.h
  z=min(j,self.N-j,Q(C));w=min(Q(1),max(0,(j-C)/(self.N-2*C)))
  return 9+((self.b-i)*C+1-z)*self.h+(4*w-1)*self.s
 def mid(self,u,v):return Q(5,2)*rat(self.signal(u,v))
 def transform(self,u,v):
  return affine_extend(u,v,Q(self.a,self.N),Q(self.b,self.N),self.mid),v
 def uv(self,i,j,bits):
  u,v=self.transform(Q(i,self.N),Q(j,self.N))
  return lattice(u,bits),lattice(v,bits)
class Mesh:
 name='mesh'
 policy='review'
 p=12;N=4096;c=1984;first=64;gap=47;columns=1300;j0=128
 L=Q(16,13)**2;H=Q(33,13)**2;s=Q(21,10**9)
 def __init__(self,columns=1300,gap=47):
  self.columns=columns;self.gap=gap
  self.last=self.first+columns-1;self.start=self.last+gap;self.end=self.start+2*columns-1
  self.M=columns*2*self.c-1;self.h=(self.H-self.L)/self.M
  assert 0<self.first<self.last<self.start<self.end<self.N and self.N-self.j0==2*self.c
 def index(self,k,side=0):
  assert 0<=k<=self.M
  if not side:
   i,j=divmod(self.M-k,2*self.c)
   return self.first+i,self.j0+j
  i,j=divmod(k,self.c)
  return self.start+i,self.j0+j if side<0 else self.N-1-j
 def signal(self,i,j,right):
  t=max(0,min(2*self.c-1,j-self.j0))
  if not right:return self.L+self.h*((self.last-i)*2*self.c+2*self.c-1-t)
  r=min(t,2*self.c-1-t)
  a=max(0,min(1,t-self.c+1))
  return 25-self.L-self.h*((i-self.start)*self.c+r)+(2*a-1)*self.s
 def transform(self,u,v):
  i,j=u*self.N,v*self.N
  V=20*v if j<=self.j0 else Q(5,8)+Q(12,31)*(v-Q(1,32))
  def X(i):return HALF*rat(self.signal(i,j,False),Q(7,4),18)
  def Z(i):return Q(5,2)*rat(self.signal(i,j,True),Q(9,2),18)
  if i<self.first:w=i*X(self.first)/self.first
  elif i<=self.last:w=X(i)
  elif i<self.start:w=blend(X(self.last),Z(self.start),(i-self.last)/self.gap)
  elif i<=self.end:w=Z(i)
  else:w=1-(self.N-i)*(1-Z(self.end))/(self.N-self.end)
  return w,V
 def uv(self,i,j,bits):
  u,v=self.transform(Q(i,self.N),Q(j,self.N))
  return lattice(u,bits),lattice(v,bits)
def design(name):
 return Mesh() if name=='mesh'else Scalar(name)
def inverse_box(T,U,V,depth=60):
 # V is invertible directly. U is strictly increasing in u on the full chart.
 if T.name=='mesh':v=V/20 if V<=Q(5,8)else Q(1,32)+(V-Q(5,8))*Q(31,12)
 else:v=V
 a,b=Q(0),Q(1)
 for z in range(depth):
  t=(a+b)/2
  if T.transform(t,v)[0]<U:a=t
  else:b=t
 return a,b,v
def legacy(u,v):
 if 2*u<=1:return u*(8+2*v*v)/9
 if 16*u<=15:return (8*u+v*v)/9
 return 1-(1-u)*(24-16*v*v)/9
