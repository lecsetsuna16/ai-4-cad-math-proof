"""Physical address template. Continuous before rounding. Boundary fixed pointwise."""
from Poly28 import *
def pt(t,h,b):return (t-b*h,t+(1-b)*h)
def move(q,h,b):return (q[0]-b*h,q[1]+(1-b)*h)
def det(x,y):return x[0]*y[1]-x[1]*y[0]
def minus(a,b):return tuple(x-y for x,y in zip(a,b))
def area(a):
 x,y,z=a;return det(minus(y,x),minus(z,x))
def jac(a,b):
 i,j=[minus(q,a[0])for q in a[1:]]
 l,r=[minus(q,b[0])for q in b[1:]]
 return [((l[t]*j[1]-r[t]*i[1])/area(a),(r[t]*i[0]-l[t]*j[0])/area(a))for t in [0,1]]
def norm(a):return max(sum(map(abs,t))for t in a)
def fan(N,K,shift,mu,beta,centers):
 # centerline list: integer column, physical point
 lam=F(shift,K);pad=F(K//2,N)
 H=[(F(i,N),q)for i,q in centers]
 def h(s):
  for (x,p),(y,q)in zip(H,H[1:]):
   if x<=s<=y:return tuple(a+(b-a)*(s-x)/(y-x)for a,b in zip(p,q))
  raise AssertionError
 def mesh(points):
  for (a,b),(c,d)in zip(points,points[1:]):
   yield (a,c,d);yield (a,d,b);yield (b,d,(0,1));yield (a,(1,0),c)
 grid=sorted({s for s,q in H}|{pad,1-pad})
 widths=[min(x,1-x,pad) for x in grid]
 S=[(pt(x,-d,lam),pt(x,d,lam))for x,d in zip(grid,widths)]
 T=[(move(h(x),-beta*d,mu),move(h(x),beta*d,mu))for x,d in zip(grid,widths)]
 mats=[];ar=br=0;L=I=0
 for a,b in zip(mesh(S),mesh(T)):
  aa,bb=area(a),area(b)
  if not aa:
   assert not bb and len(set(a))==len(set(b))==2
   continue
  assert aa>0 and bb>0
  for q,r in zip(a,b):
   assert min(r)>=0 and max(r)<=1
   if min(q)==0 or max(q)==1:assert q==r
  L=max(L,norm(jac(a,b)));I=max(I,norm(jac(b,a)))
  ar+=aa;br+=bb;mats.append([a,b])
 assert ar==br==2
 return L,I,mats
def convert(z):
 if isinstance(z,dict):return {k:convert(v)for k,v in z.items()}
 if isinstance(z,list):return [convert(x)for x in z]
 if isinstance(z,str):
  try:return F(z)
  except ValueError:return z
 return z
def read_plan(name):return convert(get('Plans-28.json')[name]['winner'])
def nominal(P,h,k):
 a=P['bands'][h];n=a['C']*P['K']
 assert 0<=k<=n
 return tuple(x+(y-x)*F(k,n)for x,y in zip(a['ends'][0],a['ends'][1]))
def index(P,h,k):
 K=P['K'];H=P['shift'];s=K//2
 r=(k*pow(H,-1,K)+s)%K-s
 i=P['bands'][h]['I']+(k-H*r)//K
 return i,i+r
def address(P,i,j):
 N=2**P['p'];K=P['K'];H=P['shift'];r=j-i;key=K*i+H*r
 assert 0<i<N and 0<j<N and abs(r)<=K//2
 for h,a in enumerate(P['bands']):
  k=key-a['I']*K
  if 0<=k<=a['C']*K:
   assert index(P,h,k)==(i,j)
   p=move(nominal(P,h,k),P['beta']*F(r,N),P['mu'])
   q=2**P['b'];u,v=(F(round(y*q),q)for y in p)
   assert 0<u<1 and u/4<=v<1
   return u,v
 raise ValueError('outside active subtable')
