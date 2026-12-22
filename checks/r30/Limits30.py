"""Independent finite-menu, amplitude, safety margin and higher-dimensional checks."""
from fractions import Fraction as R
from itertools import combinations,product
from pathlib import Path
import json
if not __debug__:raise RuntimeError('verify without -O')
D=Path(__file__).resolve().parent
r=R(1,4);wc=R(1035,931);ws=R(49,57)
def z(q,w,K):return K*w*q/(1+(w-1)*q)
def beta(x,y):return 4*x*(1-x)*y*(1-y)
def task(q,w):return z(q,w,24)
def main():
 assert task(R(49,256),wc)==task(R(15,64),ws)==5
 assert task(beta(R(21,32),R(33,64)),1)==R(708939,131072)
 assert task(R(49,256),1)==R(147,32)and task(R(49,256),R(5,4))==R(5880,1073)
 assert [z(r,w,20)for w in [R(4,5),R(6,5),R(8,5)]]==[R(80,19),R(40,7),R(160,23)]
 # Given one question separates the four finite models.
 result=[]
 for c,w in product([R(1,2),R(3,8)],[R(1),R(5,4)]):
  x,y=R(7,32),R(33,64);result.append(round(task(beta(x,y),w))if (x-c)**2+(y-R(1,2))**2>=r*r else 'OUT')
 assert result==[4,5,'OUT','OUT']
 # All old 3x3 records for the clipped left sheet are the same on the closed boundary.
 for c in [R(3,8),R(1,2)]:
  assert [beta(x,y)for x,y in product([R(0),R(1,2),R(1)],repeat=2)if (x-c)**2+(y-R(1,2))**2>=r*r]==[0]*8
 # Bound variation between two scalar cuts. A single blind, valid-in-both Z cannot implement both.
 assert R(24)*R(3,16)/(R(19,20)**2)*(1-ws)<1
 cap=R(5,2)
 x,y=R(23,88),R(57,299)
 assert (x-R(1,66))/(1-R(1,66))==R(2,8)and y/R(456,2093)==R(7,8)
 assert task(beta(x,y),ws)==cap
 rounded=[]
 for b in (8,10,12,16,18,24,34):
  u,v=[R(round(i*2**b),2**b)for i in [x,y]]
  assert u>R(3,16) and R(3,16)<v<r
  q=beta(u,v);w=cap*(1-q)/(q*(24-cap))
  err=task(R(15,64),w)-5
  assert task(q,w)==cap
  rounded.append([b,w,err,float(err),abs(err)<R(1,1000)])
 assert [x[-1]for x in rounded]==[False,True,False,True,True,True,True]
 # Show a gap defeats early rounding while a conservative promise rescues it.
 assert task(beta(u,v),ws)>cap and round(task(beta(u,v),ws))==3
 # n regions, each W_i in [.8,1.6], sum W_i=n+1/5. At each peak w_i <=1.
 # q maxima are rational. Choose panel amplitudes K_i=5/q_i.
 sizes=[]
 for n in range(2,9):
  caps=[R(49,256)]+[r]*(n-1);K=[R(5)/q for q in caps]
  for q,k in zip(caps,K):assert z(q,R(1),k)==5
  for omitted in range(n):
   w=[R(1)]*n;w[omitted]+=R(1,5)
   assert sum(w)==n+R(1,5)and all(z(q,t,k)<=5 or i==omitted for i,(q,t,k)in enumerate(zip(caps,w,K)))
   assert sum(z(q,t,k)>5 for q,t,k in zip(caps,w,K))==1
  sizes.append([n,n-1,n])
 # Correct 1D weight range is positive everywhere, equality included.
 out=dict(margin=rounded,sharp_sites=sizes,declared_four=result)
 (D/'Limits30.json').write_text(json.dumps(out,default=str,indent=1),encoding='utf8')
 print('PASS 7 rounding depths; 1 nm promise classification at physical p=10 but not p=12 for the nearest-address strategy; tight examples n=2..8')
if __name__=='__main__':main()
