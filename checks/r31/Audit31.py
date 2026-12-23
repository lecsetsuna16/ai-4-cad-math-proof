"""Independent finite-grid audit and all-depth reachability by 2-adic tail bounds."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
if not __debug__: raise RuntimeError('enable checks')
D=Path(__file__).resolve().parent
O=F(0);I=F(1);H=F(1,2);C=(H,F(3,8));R=F(1,4)
a,b=F(1,66),F(456,2093)
five=[(O,a,O,b),(a,I,O,b),(O,I,b,H),(O,I,H,I),(I,I+I,O,I)]
six=five[:3]+[(O,I,H,F(7,9)),(O,I,F(7,9),I)]+five[4:]
two=[(O,I,O,I),(I,I+I,O,I)]
W=(I,F(49,57))
def ok(x,y,c,strict=False):
 if not(0<=x<=2 and 0<=y<=1) or (x>F(7,4)and y>F(3,4)):return False
 if 1<16*x<3 and 1<16*y<3 and(16*x<2 or 16*y<2):return False
 t=(x-c)**2+(y-H)**2-R**2
 return t>0 if strict else t>=0
def z(q,K,w):return K*w*q/(1-q+w*q)
def peak(i,w):return max(z((F(49,256),F(15,64))[i],24,w),z(R,20,w))
def point(x,y):
 u=x-int(x>=1)
 return 4*u*(1-u)*y*(1-y),24 if x<1 else 20
def gate(x):return x.denominator==2 and x.numerator%4==1
def grid(i,p):
 c,w=C[i],W[i];n=1<<p
 full=tie=diff=near=0;traces=[];first=None;middle=[]
 test={3:F(3637726163,3626568075),4:F(58703,58695),5:F(58703,58695)}.get(p)
 for j,(l,r,s,t)in enumerate(five):
  for k,g in product(range(1,n),repeat=2):
   x=l+(r-l)*k/n;y=s+(t-s)*g/n
   if not ok(x,y,c):continue
   full+=1
   q,K=point(x,y)
   u=z(q,K,w);boundary=(x-c)**2+(y-H)**2==R*R
   d=F(1,1000)
   u0=round(z(q,K,w-d));u1=round(z(q,K,w+d))
   if u0!=u1 and p==3:traces.append([j,k,g,x,y,u0,u1,boundary])
   if boundary:continue
   near+=1
   if gate(u):tie+=1
   if u0!=u1:diff+=1
   if i==0 and q:
    m=round(u)+H
    threshold=m*(1-q)/(q*(K-m))
    if first==None or threshold<first:first=threshold;middle=[]
    if threshold==first:middle.append((j,k,g))
    if test:assert round(z(q,K,test))==round(u)
 if i==0:
  assert (near,tie,diff)==[(213,0,0),(976,0,2),(4170,0,11),(17218,0,48)][p-3]
  if test:assert (first+1)/2==test and peak(0,test)>5
 if p==3:assert full==214 and len(traces)==1
 return dict(c=c,p=p,closed=full,strict=near,gates=tie,pair=diff,unique=traces,first=first,
   first_indices=middle,collision=test if not i else None,bad_peak=peak(0,test)if not i and test else None)
def v2(q):
 assert q
 x,y=abs(q.numerator),q.denominator
 return (x&-x).bit_length()-(y&-y).bit_length()
def tail(l,r):
 c=r-l;v=v2(c);m=max(0,v,v-v2(l)if l else 0)
 vals=[2*(v-m-1)]
 for i in range(2**m+1):
  x=l+c*F(i,2**m)
  if x*(1-x):vals.append(v2(x*(1-x)))
 return v,m,max(vals)
def all_depth(boxes,i):
 c,w=C[i],W[i];table=[];points=set()
 for j,(l,r,s,t)in enumerate(boxes):
  side=int(l>=1);K=(24,20)[side]
  X=tail(l-side,r-side);Y=tail(s,t)
  for h in (H,5*H,9*H):
   prod=h/(4*(w*(K-h)+h))
   bounds=[max(d0,v+(other[2]-v2(prod))//2)for (v,d0,_),other in [(X,Y),(Y,X)]]
   n,m=[2**e for e in bounds]
   assert n*m<10**6
   hits=[]
   for a,b in product(range(n+1),range(m+1)):
    x=l+(r-l)*a/n;y=s+(t-s)*b/m
    q,k=point(x,y)
    if q and q==4*prod and ok(x,y,c):
     assert z(q,k,w)==h
     hits.append([x,y]);points.add((x,y))
   table.append(dict(face=j,target=h,x=X,y=Y,depths=bounds,retained=hits))
 return dict(c=c,table=table,points=sorted(points),off_circle=[p for p in sorted(points) if ok(*p,c,True)])
def main():
 gridcheck=[grid(i,p)for i in (0,1)for p in range(3,7)]
 caps={key:[all_depth(c,i)for i in [0,1]]for key,c in [('two',two),('five',five),('six',six)]}
 for k,z0 in caps.items():
  for r in z0:print(k,r['c'],'max denominator bits',max(max(t['depths'])for t in r['table']),'hits',r['points'],'off-circle',r['off_circle'])
 assert not caps['five'][0]['off_circle']and not any(d['off_circle']for d in caps['two'])
 assert (R,F(5,6))in caps['six'][0]['off_circle']and (F(23,88),F(57,299))in caps['six'][1]['off_circle']
 assert F(456,19)==24 and 2093%19 and 66%19 and (2093-912)==1181
 assert F(3,8)<F(7,9) and F(7,9)>F(3,4)
 assert F(24)*F(3,16)*F(20,19)**2*(1-F(49,57))==F(4800,6859)
 prior=[]
 for w in [F(4,5),F(1),F(8,5)]:
  for c in C:
   old=[round(z(*point(x,y),w))if ok(x,y,c)else 'OUT'for x,y in product((O,H,I),repeat=2)]
   assert old==[0]*4+['OUT']+[0]*4
   prior.append(old)
 qual={}
 for p in (1,2,3,4):
  N=1<<p
  qualify=[(x,y)for x,y in product([F(k,N)for k in range(1,N)],repeat=2)
        if ((x-C[0])**2+(y-H)**2-R**2)*((x-C[1])**2+(y-H)**2-R**2)<0]
  qual[p]=qualify
 assert not qual[2]and len(qual[3])==4 and (R,F(3,8))in qual[3]
 for c in C:
  for x,y in ((R,F(5,6)),(F(23,88),F(57,299))):
   assert ok(x,y,c,True)and x>F(3,16)and z(*point(x,y),W[int(y<H)])==F(5,2)
 (D/'Audit31.json').write_text(json.dumps(dict(counts=gridcheck,tails=caps,qual=qual,free=old),indent=1,default=str),encoding='utf8')
 print('PASS exact old-grid and dyadic reachability')
if __name__=='__main__':main()
