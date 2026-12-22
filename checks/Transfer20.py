"""Certified use of an actual vector reply as a shared control constraint.
Parameters supplied by public code, indexed by physical pole, never by chart copy."""
from Gate20 import *
from itertools import product
from collections import Counter
from hashlib import sha256
import json
def check_bound(d,m,p):
 assert d>0 and p>=0
 return outer_ok(m,d,p)
class Transfer(Gate):
 def __init__(self,j,g):
  super().__init__(j,g)
  self.v=[a[1] for a in j['w']]
  self.combos=0
 def normd(self,f):return sum(self.v[i]*v[0] for i,v in f.items())
 def variants(self):
  opts=[(l,h) if l<h else (l,)for l,h in zip(self.L,self.H)]
  if sum(len(o)>1 for o in opts)<=3:
   return [[w[g] for g in self.group] for w in product(*opts)]
  return []
 def test_end(self,f):
  # Endpoint-specific *bounds*, with the same observation multiplier at all endpoints.
  # Weight centers, plus per-pole residual cushions.
  for w in self.verts:
   D=P=0
   y=[0]*3;z=[0]*3
   for i,(d,p,x1,x2,x3,s) in f.items():
    r=w[i];e=self.e[i];D+=d*(r-e);P+=abs(p)*(r+e)
    for k,x in enumerate((x1,x2,x3)):
     y[k]+=x*r;z[k]+=abs(x)*e+s*(r+e)
   if not check_bound(D,[abs(a)+b for a,b in zip(y,z)],P):return False
  return True
 def test_box(self,f):
  # Identical sign tracking across terms of the same group. One common factor 2.
  D=P=0;slack=[0]*3;upper=[0]*3;y=[0]*3
  coeff=defaultdict(lambda:[0,0,0])
  for i,(d,p,x1,x2,x3,s) in f.items():
   k=self.group[i];e=self.e[i];hi=self.H[k]+e
   D+=d*(self.L[k]-e); P+=abs(p)*hi
   for a,x in enumerate((x1,x2,x3)):
    coeff[k][a]+=x;slack[a]+=abs(x)*e+s*hi
  for k,v in coeff.items():
   a,b=self.L[k],self.H[k]
   for j,t in enumerate(v):y[j]+=(b+a)*t;upper[j]+=(b-a)*abs(t)
  return check_bound(2*D,[abs(y[k])+upper[k]+2*slack[k]for k in range(3)],2*P)
 def transport(self,f,h,l,m):
  # All weights have the same units here. Noise per component is half a nm.
  a,y,t=h
  b=self.normd(f);u=self.normd(t)
  r=l*b;s=m*u;d=gcd(r,s);r//=d;s//=d
  A=2*self.t*s; B=2*self.t*r
  V={i:[A*d,A*d,A*x,A*w,A*z,0] for i,(d,x,w,z)in f.items()}
  for i,(d,x,w,z)in t.items():
   v=V.setdefault(i,[0]*6)
   v[1]-=d*B
   for k,X in enumerate((x,w,z)):v[k+2]+=2*r*d*y[k]-X*B
   v[5]=r*d
  return self.test_end(V) if self.verts else self.test_box(V)
 def comp(self,f):
  if super().comp(f):
   self.used[0]+=1
   return True
  if self.verts and self.test_end({i:[d,d,x,y,z,0]for i,(d,x,y,z)in f.items()}):
   self.used[1]+=1;return True
  if not self.trial:return False
  eligible=[(k,h) for k,h in enumerate(self.hist)if not f.keys().isdisjoint(h[2])]
  for l in (4,8,2,12,1,6,10,14,16,3,5,7,9,11,13,15):
   for k,h in eligible:
    self.combos+=1
    if self.transport(f,h,l,16):
     self.used[2+k]+=1
     self.trace.append([k,l]);return True
  return False
 def prove(self,cap=96,trial=True):
  self.used=Counter();self.trace=[];self.trial=trial
  self.verts=self.variants()
  p=super().prove(cap)
  p['used']=[self.used[i]for i in range(len(self.hist)+2)]
  p['method']='transfer' if trial else 'static'
  if p['ok']:
   p['dual']=self.trace
  return p
