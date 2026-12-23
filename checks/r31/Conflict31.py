"""Construct a common integer reply for a specified legal coarser-grid address.
Witness code is determined per position. Source weights never change.
"""
from Integer31 import *
def common(z,b,k,c,w,x,y):
 d,s,r,m,t=frame(z,2**b)
 assert eligible(x*s,y*s,(d,s,r,m,t),[c]),'not a protected position'
 a=F(x,2**b);h=F(y,2**b);p=int(a>1);K=K0(z)[p];a-=p
 u=q(z['rho'])/100000;v=q(z['eta'])
 def ends(l):
  i,j=l-u,l+u
  return (i if l<=F(1,2)else j,min(j,max(i,F(1,2))))
 X=ends(a);Y=ends(h)
 def realize(t,beta):
  X0,Y0=[w*(1-beta)+v*beta for w,v in (X,Y)]
  B=4*X0*(1-X0)*Y0*(1-Y0);n=K*t*B/(1-B+t*B)
  e=(2*beta-1)*v
  return dict(code=rn(n+e),position=[X0+p,Y0],bias=e,unrounded=n+e)
 n=max(realize(t,F(0))['code'] for t in w)
 examples=[]
 for t in w:
  l,g=F(0),F(1)
  for _ in range(160):
   if realize(t,l)['code']==n:rec=realize(t,l);break
   if realize(t,g)['code']==n:rec=realize(t,g);break
   m=(l+g)/2;rec=realize(t,m)
   if rec['code']==n:break
   if rec['code']>n:g=m
   else:l=m
  assert rec['code']==n and abs(rec['bias'])<=v
  assert abs(rec['position'][0]-(a+p))<=u and abs(rec['position'][1]-h)<=u
  examples.append(rec)
 return dict(point=[a+p,h],sources=w,peaks=[peak(z,c,t)for t in w],proof=examples)
def main():
 out=[]
 for ix,row in enumerate(load('GridProof31.json')[:2]):
  z=load('Dev31.json')[ix];k,b,p=row['collision'];c=int(k[0])
  assert c==1 and p['robust_orbits']==0
  w=list(map(q,p['weights']))
  assert peak(z,c,w[0])==5-q(z['gamma']) and peak(z,c,w[1])>5
  if ix==0:assert peak(z,c,w[1])==5+q(z['gamma'])
  # Offer all centers on the right half plus left-panel positions in a full grid.
  # Search for a concrete address where a nominal distinction is destroyed by bounded errors.
  n=1<<b;fr=frame(z,n)
  rec=None
  for x,y in product(range(1,2*n),range(1,n)):
   if not eligible(x*fr[1],y*fr[1],fr,[c]):continue
   i=int(x>=n)
   T=4*(x-i*n)*(n-(x-i*n))*y*(n-y)
   V=F(T,n**4);K=K0(z)[i]
   if rn(K*w[0]*V/(1-V+w[0]*V))!=rn(K*w[1]*V/(1-V+w[1]*V)):
    rec=common(z,b,k,c,w,x,y);break
  if rec is None:rec=common(z,b,k,c,w,3*n//2,n//2)
  out.append(rec)
 (D/'Conflict31.json').write_text(json.dumps(out,default=str,indent=1),encoding='utf8')
 print('PASS common reports at b=6,8',[(r['point'],r['proof'][0]['code'])for r in out])
if __name__=='__main__':main()
