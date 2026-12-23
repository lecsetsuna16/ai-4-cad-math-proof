"""Independent check of the four actual complete surfaces by tensor Bernstein subdivision.
Run with Weights33.json present. No imports from the proposal."""
from fractions import Fraction as F
from math import comb
from itertools import product
import json
from pathlib import Path
if not __debug__:raise ValueError('assertions required')
O=F(1);H=O/2
def bern(n,x):return [comb(n,i)*(1-x)**(n-i)*x**i for i in range(n+1)]
def inverse(n):
 T=[bern(n,F(k,n))+[int(j==k)*O for j in range(n+1)]for k in range(n+1)]
 for i in range(n+1):
  m=T[i][i];T[i]=[x/m for x in T[i]]
  for j in range(n+1):
   if j!=i:T[j]=[x-y*T[j][i]for x,y in zip(T[j],T[i])]
 return [q[n+1:]for q in T]
A,B=inverse(12),inverse(4)
def evalp(u,v,a,b):
 S=O*0;V=[F(0)]*3;P=V[:]
 for (i,x),(j,y) in product(enumerate(bern(3,u)),enumerate(bern(1,v))):
  w=1 if j or i>1 else [a,b][i]
  S+=x*y*w
  for h,q in enumerate(([0,1,429,430][i],j*20,[0,2,-2,0][i])):
   V[h]+=w*x*y*q;P[h]+=x*y*q
 return [z-S*t for z,t in zip(V,P)],S
def check(a,b):
 def gap(i,j):
  U,S=evalp(F(i,12),F(j,4),a,b)
  return sum(x*x for x in U)-25*S*S
 E=[[gap(i,j)for j in range(5)]for i in range(13)]
 G=[[sum(c*d for c,d in zip(b,x))for b in B]for x in E]
 M=[[sum(v*w for v,w in zip(k,t))for k in A]for t in zip(*G)]
 def proof(R,n):
  if max(map(max,R))<0:return 1
  assert n>0
  L=[];U=[]
  for row in R:
   l=[];r=[]
   while row:
    l.append(row[0]);r.append(row[-1]);row=[(x+y)/2 for x,y in zip(row,row[1:])]
   L.append(l);U.append(r[::-1])
  return proof(L,n-1)+proof(U,n-1)
 return proof(M,12)
def main():
 obj=json.loads(Path('Weights33.json').read_text(encoding='utf8'))
 assert obj['control_x']==[0,1,429,430]and obj['control_y']==[0,20]and obj['control_z']==[0,2,-2,0]
 assert obj['threshold_um']==5 and obj['reference']=='all weights one'
 x,y=map(F,obj['common']);assert x==y==F(19,20)
 def code(w,k):
  assert F(15,16)<=w<=1
  return min((1<<k)-1,((16*w-15)*(1<<k))//1)
 assert code(x,2)==0
 for v,t in [(x,'center_x_error'),(F(61,64),'forced_by_two_each')]:
  p,n=evalp(H,0,v,v)
  assert p[0]/n==F(obj[t])>5
 # This conservative bound needs only W<=1. In this instance even before division it is strict.
 assert (215+3*214)*F(1,8)*F(3,64)>5
 trials={}
 for i,j,a,b,z in obj['pass_rows']:
  a,b=F(a),F(b)
  assert i+j==3 and code(a,i)==code(x,i)and code(b,j)==code(y,j)
  assert 1-min(a,b)>F(1,2**30)
  trials[i]=check(a,b)
 assert sorted(trials)==list(range(4))
 print('PASS four entire surfaces; number of Bernstein leaves by split allocation',trials)
if __name__=='__main__':main()
