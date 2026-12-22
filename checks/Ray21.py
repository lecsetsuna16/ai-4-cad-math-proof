"""Exact checks on source candidates. No truth table, replay files or original panel imports.
Parameters h,p are signed integer ticks: beta=1+h/R, residual in tolerances=p/S."""
from fractions import Fraction as F
from math import isqrt
from Select20 import basis,over
from functools import lru_cache
R=1<<44
S=1<<36
K=(F(189,500),F(189,500),F(1500,3969))
def even(a,b):
 q,r=divmod(a,b)
 return q+int(2*r>b or (2*r==b and q%2))
def base(j):
 m=[x[1] for x in j['w']]
 assert j['G'][0]=='B'and j['G'][1]==j['t'] and j['G'][2]*5==6*j['t']
 for i,((l,b,t),(e,r))in enumerate(zip(j['w'],j['W'][2],strict=True)):
  assert F(b,j['wscale'])==F(2)**(e-j['b'])*((1<<j['b'])+r)
  a,y,z=j['G'][5][i]
  for x,q,k in zip(j['X'][i],(2*a+z%2,2*y+z%2,z),K):
   assert F(x,j['unit'])==q*2*k*j['t']/1000
 gauge=m.index(max(m));assert max(m)==j['wscale']
 d=None
 if not j['D']:
  d=next(( (i,k)for i,b in enumerate(m) if i!=gauge for k,v in enumerate(m) if i!=k and v==b),None)
  assert d
 return gauge,d
def fmt(x):return [list(map(int,x[0])),[list(map(int,t))for t in x[1]]]
def legit(j,X,meta):
 h,p=X;gauge,d=meta
 if len(h)!=len(j['w'])or len(p)!=len(h)or h[gauge]!=0:return False
 if d and (h[d[1]]-h[d[0]])*(1<<30)<=R:return False
 for i,(l,v,r)in enumerate(j['w']):
  a=v*(R+h[i])
  if not (l*R<a<=r*R and (a<r*R or a==R*j['wscale'])):
   if not (l==r==v==j['wscale']and not h[i]):return False
  if j['D'] and v==j['wscale'] and h[i]:return False
  y=p[i]
  # strict interior in the anisotropic, unrounded BCC cell
  if len(y)!=3 or any(abs(t)*k.denominator>=2*S*k.numerator for t,k in zip(y,K)):return False
  if sum(abs(t)*k.denominator*(189*1500//k.numerator)for t,k in zip(y,K))>=3*S*189*1500:return False
 if j['D']:
  s={}
  for t,(_,m,_) in zip(h,j['w']):
   if s.setdefault(m,t)!=t:return False
 return True
def endpoint(a,b):
 h,x=a;w,y=b
 return [v-u for u,v in zip(h,w)]
def affine(a,b,lam):
 return tuple((lam.denominator-lam.numerator)*x+lam.numerator*y for x,y in zip(a,b))
def nm(v,M):return tuple(even(x*M,v[-1])for x in v[:3])
def high(v):return sum(t*t for t in v[:3])>v[3]**2
def magnitude(v,M):
 a=sum(x*x for x in v[:3])*M*M
 return isqrt(a//(v[-1]**2))
class Verify:
 def __init__(self,j,g):
  self.j=j;self.g=g;self.M=1000*j['t'];self.ids=g['addresses']
  self.meta=base(j);self.cache={}
  self.H=F(1000*sum(max(v)-min(v)for v in zip(*j['X'])),j['t']*j['unit'])
 def raw(self,k):
  if k not in self.cache:
   j=self.j;f=basis(self.g,self.ids[k])
   t={i:c*j['w'][i][1] for i,c in f.items()};d=sum(t.values())
   r=[sum(c*j['X'][i][a]for i,c in t.items()) for a in range(3)]
   self.cache[k]=([(i,c,*(x*d-y for x,y in zip(j['X'][i],r)))for i,c in t.items()],d*j['unit']*j['t'])
  return self.cache[k]
 def point(self,z,k):
  h,p=z;v,D=self.raw(k);x=y=a=b=c=e=d=0
  for i,s,u,v0,w in v:
   l=s*h[i];m=l+s*R
   x+=l*u;y+=l*v0;a+=l*w
   b+=m*p[i][0];c+=m*p[i][1];e+=m*p[i][2];d+=m
  assert d>0
  return (1000*S*x+D*b,1000*S*y+D*c,1000*S*a+D*e,D*S*d)
 def replay(self,z,hist):
  return legit(self.j,z,self.meta) and all(nm(self.point(z,k),self.M)==tuple(y)for k,y in hist)
 def safe(self,z):
  r=max(map(abs,z[0]))
  return F(r,R-r)*self.H<=F(3,20)
 def certify(self,A,B,k):
  # on [0,g] the global bound holds. On [d,1] one actual address is over.
  a=self.point(A,k);b=self.point(B,k)
  if not high(b):return None
  bound=F(3,20)/(self.H+F(3,20))
  h=max(map(abs,A[0]));w=max(map(abs,endpoint(A,B)))
  g=min(F(1,4),(R*bound-h)/max(w,1))
  if g<=0:return None
  # The norm sublevel on a positive-denominator segment is an interval.
  d=F(1)
  for m in range(1,29):
   z=1-F(1,1<<m)
   if high(affine(a,b,z)):d=z;break
  if d==1 or g>=d:return None
  return dict(k=k,good=str(g),bad=str(d),peak_nm=magnitude(b,self.M))
 def kind(self,A,B,hist):
  changed=[i for i,h in enumerate(endpoint(A,B))if h!=0 or A[1][i]!=B[1][i]]
  sets=[sum(i in changed for i,*_ in self.raw(k)[0]) for k,_ in hist]
  if not sets or not any(sets):return 'absent'
  if A[1]==B[1] and any(v>=2 for v in sets):return 'weights'
  return 'mixed'
