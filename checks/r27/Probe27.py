"""B. Precommitted chart and online protocol. No labels, source or test bank."""
from Atlas27 import D,F,G,T,Y,Z,A,gain,BOX,row,dot
from functools import lru_cache
import json
def restore(a):
 if type(a)==list:return [restore(x)for x in a]
 if type(a)==dict:return {k:restore(x)for k,x in a.items()}
 return F(a) if type(a)==str else a
def fetch(key='15-10000'):
 return restore(json.loads((D/'Plans-27.json').read_text())['plans'][key])
def H(P,i,rev=False):
 for (j,a),(k,b)in zip(P['knots'],P['knots'][1:]):
  if rev and a<=i<=b:return j+(i-a)*(k-j)/(b-a)
  if not rev and j<=i<=k:return a+(i-j)*(b-a)/(k-j)
 raise ValueError('outside')
def warp(P,i,j):
 N=1<<P['p'];m=N//P['g'];u=H(P,i)
 a=P['alpha']
 v=(1-a)*u+a*H(P,min(N-m,max(m,j)))
 if j<m:v=v*F(j,m)
 elif j>N-m:v=1-(1-v)*F(N-j,m)
 return u,v
def inverse(P,u,v):
 N=1<<P['p'];m=N//P['g'];a=P['alpha'];i=H(P,u,True)
 l,r=[(1-a)*u+a*H(P,t)for t in (m,N-m)]
 return i,(m*v/l if v<l else N-m*(1-v)/(1-r) if v>r else H(P,(v-(1-a)*u)/a,True))
def address(P,i,j):
 n=1<<P['p'];b=1<<P['b']
 assert 0<i<n and 0<j<n
 u,v=warp(P,i,j);u,v=F(round(b*u),b),F(round(b*v),b)
 assert 0<u<1 and u/4<=v<1
 return u,v
def place(P,h,k):
 a=P['bands'][h]
 assert 0<=k<a['slots']
 c,r=divmod(k,P['K'])
 i=P['first_column'][h]+c;j=i+r-a['pad']
 u,v=warp(P,i,j)
 cut=(T*u+Z*(v-u)-a['t'])/A(u)
 return (i,j),cut
def floorcut(P,h,t):
 l,r=-1,P['bands'][h]['slots']
 while r-l>1:
  k=(r+l)//2
  if place(P,h,k)[1]<=t:l=k
  else:r=k
 return l
def ask_B(P,read):
 # The upper and lower sentinels are prior inequalities, not paid replies.
 a,c=P['bands'];S=a['slots']
 left=floorcut(P,0,-Y);right=floorcut(P,0,Y)+1
 assert 0<=left<right<S
 def price(k):
  return -Y if k==left else Y if k==right else place(P,0,k)[1]
 log=[]
 def pay(h,k,roundno):
  (i,j),q=place(P,h,k)
  ans=read(i,j);assert type(ans)==list and len(ans)==3 and ans[1:]==[0,0]
  log.append([roundno,i,j,ans])
  return ans[0]>P['bands'][h]['t']
 d=0;l=left;r=right
 while r-l>1:
  d+=1;k=(l+r)//2
  if pay(0,k,d):r=k
  else:l=k
 assert 0<=price(r)-price(l)<=a['gap']
 # Both indices computed before the last batch.
 lo=floorcut(P,1,price(l)-P['guard'])
 hi=floorcut(P,1,price(r)+P['guard'])+1
 assert 0<=lo<hi<c['slots']
 low=pay(1,lo,d+1);high=pay(1,hi,d+1)
 assert not(low and not high)
 label='fail'if low else 'pass'if not high else 'review'
 keys={place(P,0,k)[0]for k in [l,r]if left<k<right}
 packet=[q[1:]for q in log[:-2]if tuple(q[1:3])in keys]+[q[1:]for q in log[-2:]]
 assert len(log)<=P['budget']and len(packet)<=4
 return label,log,packet
def decide(lo,hi):
 if lo>hi:return 'conflict'
 if hi<=T:return 'pass'
 if lo>T:return 'fail'
 if T-G<lo and hi<T+G:return 'review'
 return 'unresolved'
def check_packet(P,packet):
 # A second analytic receiver. Reconstruct only inequalities relevant
 # to each sign of e=E-T. No path, claimed endpoint or label is needed.
 neg,pos=None,None
 v0=[(-Y,F(0))]
 v1=[( Y,F(0))]
 u0=[];u1=[]
 for i,j,ans in packet:
  assert ans[1:]==[0,0]
  side=0 if i<P['first_column'][1]else 1
  r=P['bands'][side];k=(i-P['first_column'][side])*P['K']+j-i+r['pad']
  assert place(P,side,k)[0]==(i,j)
  address(P,i,j)
  y=place(P,side,k)[1];a=gain(H(P,i))
  if ans[0]>r['t']:(v1 if not side else u1).append((y+r['err'],a))
  else:(v0 if not side else u0).append((y-r['err'],a))
 # Upper e from first-positive, second-negative; lower e from opposite pair.
 for c,t in v1:
  for d,s in u0:
   val=(c-d)/(s-t)
   pos=val if pos is None else min(pos,val)
 for c,t in v0:
  for d,s in u1:
   val=(c-d)/(s-t)
   neg=val if neg is None else max(neg,val)
 return decide(T+(neg if neg!=None else -1),T+(pos if pos!=None else 1))
