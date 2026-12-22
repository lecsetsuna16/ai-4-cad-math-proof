"""All-address adversaries, actual Bernstein representations, fixed algebraic constants,
receiver checks. This file needs only the Python standard library."""
from Select25 import *
from collections import Counter
if not __debug__:raise RuntimeError('Do not disable assertions')
def check13():
 n=8192;d=10**12
 x,y=3476321511798,3593770685034
 r,s=3476321767708,3593770718529
 assert 3*d<=x<r<=4*d and 3*d<=y<s<=4*d
 assert x*x+y*y<((5-G)*d)**2 and r*r+s*s>((5+G)*d)**2
 for a,b in [(x,r),(y,s)]:
  for j in range(1,n):
   for h in (1,3,5,7):
    target=9*n*n*h*d
    # First i where the larger of the two values could reach h/2.
    i=max(1,-((2*b*j*j-target)//(16*b*n)))
    if i>1:assert 2*b*(8*n*(i-1)+j*j)<target
    assert i>=n or 2*a*(8*n*i+j*j)>target
 print('p13: no half boundary between values, all',(n-1)**2,'interior addresses')
def check14():
 p=14;n=2**p
 # All necessary odd-square residues. Independent of root-lifting code.
 v={k*k%(2*n)for k in range(1,n//2,2)}
 assert v==set(range(1,2*n,8))
 for k in v:
  b=oddroot(k,p)
  assert b*b%(2*n)==k
 lo=ceil((9*n*n*L-4)/32);hi=floor((9*n*n*H-4)/32)
 assert hi-lo+2==15728641<2**24
 # Test endpoints in the complete explicit construction modulo each period.
 step=8*n//32
 for i in range(step):
  for k in [lo+i,hi-i]:
   a,b=square_node(p,k)
   assert 2*a>=n and 16*a<=15*n and 8*a*n+b*b==32*k+4
 w=F(32,9*n*n)
 assert 2*(F(32,5)*w)**2<F(1,1000)**2
 local=w*(37*F(5001,1000)**2-288)/7/(F(4999,1000)*F(5,2))
 assert local<G
 print('p14: sentinels',lo-1,hi+1,'straddling-diameter <=',float(local))
def check_axis():
 x=F(33,10);r=x+4*G;y=F(18781639305449,5*10**12)
 assert x*x+y*y<(5-G)**2 and r*r+y*y>(5+G)**2
 assert all(round(F(i,65536)*x)==round(F(i,65536)*r) for i in range(65537))
 for k in ['rational','pow6','silver']:
  err=radius(k,16)
  S=2*(F(32,5)*((H-L)/2**26+2*err))**2
  assert S<G*G
  print(k,'p16 global',float(S)**.5)
 for p in range(7,60):
  a,q=isilver(p)
  for t in [L,H,(L+H)/2]:
   i,j=near('silver',p,t)
   assert 0<i<2**p and 0<j<2**p
   assert abs(field('silver',F(i,2**p),F(j,2**p))-t)<=radius('silver',p)
 for name in ['patch_mix','mesh_mix']:
  (a,mb),(b,a2)=axes(name,F(1),1 if name=='mesh_mix'else half)
  assert -mb==b and a==a2 and (a*a+b*b)*F(101,100)**2>1
  for x in (3,4):
   for y in (3,4):
    assert all(F(3,20)<=val<=F(3,4) for val in [half/(a*x-b*y),F(5,2)/(b*x+a*y)])
 assert 2*(F(101,100)*F(5,2)/F(3,20)**2*F(8,5)/2**32)**2<G**2
 print('axis all-grid p16 and mixed upper constants OK')
def geometry():
 # Actual degree elevation and rationalization with a nonconstant denominator.
 def B(n,i,t):return comb(n,i)*t**i*(1-t)**(n-i)
 def ev(C,t):return sum(a*B(len(C)-1,i,t)for i,a in enumerate(C))
 def reparam(u,v):
  return (u*(8+2*v*v)/9 if 2*u<1 else (8*u+v*v)/9 if 16*u<=15 else 1-(1-u)*(24-16*v*v)/9)
 for d in [2,6]:
  for i in range(12):
   for j in range(12):
    u,v=F(i,11),F(j,11)
    s=field('pow'+str(d),u,v)
    A=[ev([F(8*h+(k==d),9)for k in range(d+1)],v)for h in (0,1)]
    assert ev(A,u)==s==ev([A[0],sum(A)/2,A[1]],u)
    # product by (1+u); weights 1,3/2,2.
    assert ev([A[0],(2*A[0]+A[1])/2,2*A[1]],u)/ev([1,F(3,2),2],u)==s
    U=reparam(u,v)
    assert 0<=U<=1
    if 1<=2*u and 16*u<=15:assert U==field('pow2',u,v)
    for typ in ('mesh_mix','patch_mix'):
     w=[1-max(u,v),max(0,u-v),max(0,v-u),min(u,v)]if typ=='mesh_mix'else[(1-u)*(1-v),u*(1-v),(1-u)*v,u*v]
     corners=[axes(typ,F(a),F(b))for a,b in [(0,0),(1,0),(0,1),(1,1)]]
     assert axes(typ,u,v)==[tuple(sum(z*C[l][h]for z,C in zip(w,corners))for h in (0,1))for l in (0,1)]
 print('elevation, positive weights, piecewise reparameterization and mixing checks OK')
def replay():
 X=json.loads((P/'Questions-25.json').read_text());Y=json.loads((P/'Truth-25.json').read_text())
 count=Counter()
 for job,(x,y)in zip(X,Y,strict=True):
  x,y=F(x),F(y);p=job['p'];n=2**p;k=job['kind']
  R=job['records'];assert len(R)==len({(i,j)for i,j,r in R})
  assert all(reply(k,n,i,j,x,y)==r for i,j,r in R)
  A=receive(k,p,R,'review',G)['label'];val=x*x+y*y
  assert (A=='pass'and val<=25)or(A=='fail'and val>25)or(A=='review'and(5-G)**2<val<(5+G)**2)
  if not (5-G)**2<val<(5+G)**2:
   assert receive(k,p,R,'promise',G)['label']==('pass'if val<25 else'fail')
  if k=='pow2':
   assert all(reply('rechart',n,i,j,x,y)==r for i,j,r in R)
   assert receive('rechart',p,R,'review',G)['label']==A
   assert all(2*i>=n and 16*i<=15*n for i,j,r in R)
  count[A]+=1
 assert len(X)==216
 assert verdict(F(25), (5+G)**2,'review',G)=='need-more'
 assert verdict(F(25), (5+G)**2,'review',G,True,False)=='review'
 assert receive('axis',4,[[1,1,[2,0,2]]],'review',G)['label']=='conflict'
 print('histories and closed/open endpoints',dict(count))
half=F(1,2)
if __name__=='__main__':
 check13();check14();check_axis();geometry();replay()
