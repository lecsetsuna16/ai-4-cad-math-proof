"""Independent identities and replay. Only stdlib. Does not import the chart
designer, receiver, CP compiler, selector or evaluator."""
from pathlib import Path
from fractions import Fraction as F
from math import comb
from functools import lru_cache
from collections import Counter
import gzip,json
P=Path(__file__).resolve().parent
g=F(1,10**7)
if not __debug__:raise ValueError('assertions required')
def sqrtseries(t,a,d):
 # (a+sqrt(t))^d, even and odd parts evaluated by repeated multiplication
 q,r=F(1),F(0)
 for k in range(d):q,r=a*q+t*r,q+a*r
 return q,r
def formula(rev,u,v):
 n=4096 if rev else 2048;L=F(1,32);H=1-L
 m=7856640 if rev else 3928320
 s=F(26,10**9)
 if rev:
  x=(H-min(H,max(L,u)))*n*2046
  j=v*n
  if j<=2046:r=x+1-j;o=-s
  elif j>=2050:r=x+1-n+j;o=3*s
  else:r=x-2045;o=s*(j-2047)
  t=9+7*r/m+o
 else:
  r=(H-min(H,max(L,u)))*n*2046+1-v*n
  t=9+(7+g*g)*r*2/(2*m-1)
 d,z=sqrtseries(t,F(7,2),12)
 w=F(5,2)*z
 if u<L:w=w*32*u
 if u>H:w=d-32*(1-u)*(d-w)
 return [d,w,d*v,w*v]
def checknets():
 for net in json.loads((P/'Nets-26.json').read_text()):
  gray=net['contract']=='review';U,V=[list(map(F,r))for r in net['breaks']]
  assert U==[0,F(1,32),F(31,32),1]
  assert V==([0,F(2046,4096),F(2050,4096),1] if gray else [0,1])
  X,Y=net['shape'];A=net['controls']
  assert X==19 and Y==7*(len(V)-1)+1 and len(A)==X*Y
  assert all(z[0]>0 and len(z)==4 for z in A)
  def b(n,s):return [comb(n,k)*s**k*(n-s)**(n-k)for k in range(n+1)]
  ratio=None;count=0
  for i in range(3):
   for j in range(len(V)-1):
    for x in range(7):
     for y in range(8):
      row=[(c*d,A[(6*i+r)*Y+7*j+s])for r,c in enumerate(b(6,x))for s,d in enumerate(b(7,y))]
      ref=formula(gray,U[i]+(U[i+1]-U[i])*x/6,V[j]+(V[j+1]-V[j])*y/7)
      value=[sum(w*z[k]for w,z in row)for k in range(4)]
      if ratio==None:ratio=value[0]/ref[0]
      assert ratio>0 and all(w==a*ratio for w,a in zip(value,ref))
      count+=1
  print('PASS full polynomial identity',net['contract'],len(A),'physical poles, checks',count)
@lru_cache(None)
def addr(name,i,j,b):
 if name!='mesh':
  n=4096 if name=='review'else 2048
  D,U,V,_=formula(n==4096,F(i,n),F(j,n))
  u,v=U/D,V/D
 else:
  n=4096
  t=F(16,13)**2;h=(F(33,13)**2-t)/5158399
  assert 128<=j<=4095
  if 64<=i<=1363:
   s=t+h*((1364-i)*3968-1-(j-128))
   D,U=sqrtseries(s,F(7,4),18)
   u=U/(2*D)
  else:
   assert 1410<=i<=4009
   a=j-128 if j<2112 else 4095-j
   z=25-t-h*((i-1410)*1984+a)+(1 if j>=2112 else -1)*F(21,10**9)
   D,U=sqrtseries(z,F(9,2),18);u=5*U/(2*D)
  v=F(5,8)+F(3*(j-128),8*3968)
 if b:
  def even(x):
   a,c=divmod(x.numerator*(1<<b),x.denominator)
   return F(a+int(2*c>x.denominator or 2*c==x.denominator and a%2),1<<b)
  u,v=even(u),even(v)
 assert 0<u<1 and 0<v<1 and(name!='mesh'or v>=u)
 return u
def row(r,name,b,x,y,box):
 _,i,j,res=r;u=addr(name,i,j,b)
 assert res[1]==0
 if name=='mesh':x,y=(12*x-5*y)/13,(5*x+12*y)/13
 for a,w,z in zip(box,(x,y),res[::2]):
  assert abs(w*u-z)<F(1,2) or (abs(w*u-z)==F(1,2)and z%2==0)
  a[0]=max(a[0],(2*z-1)/(2*u));a[1]=min(a[1],(2*z+1)/(2*u))
def checklogs():
 true=json.loads((P/'Truth-26.json').read_text())
 jobs=json.loads(gzip.decompress((P/'Receipts-26.json.gz').read_bytes()))
 count=Counter()
 for target in jobs:
  name=target['name'];b=target['bits'];x,y=map(F,true[target['case']]);z=x*x+y*y
  promised=name=='promise'
  if promised:assert z<=(5-g)**2 or z>=(5+g)**2
  R=target['log'];ver=target['decision']
  assert len(R)==len({(i,j)for _,i,j,_ in R})<=dict(promise=22,review=24,mesh=25)[name]
  bounds=([[F(16,13),F(33,13)],[F(51,13),F(68,13)]]if name=='mesh'else [[F(3),F(4)]for i in range(2)])
  for r in R:row(r,name,b,x,y,bounds)
  l,h=[sum(a*a for a in col)for col in zip(*bounds)]
  assert l<=z<=h
  if ver=='pass':assert (h<(5+g)**2 if promised else h<=25)
  elif ver=='fail':assert (l>(5-g)**2 if promised else l>25)
  else:assert ver=='review' and not promised and (5-g)**2<l<=h<(5+g)**2
  count[name,b,ver]+=1
 print('PASS replay',len(jobs),'cases;',sum(len(j['log'])for j in jobs),'actual responses')
 print(sorted(count.items()))
if __name__=='__main__':
 checknets();checklogs()
