"""Same contract on the 14-bit chart and on a physical dyadic U grid.
Callbacks supply integers for requested points only. Offline target lookup
is computed from the published formula. It consumes no source calls."""
from Maps26 import *
from math import floor
def region(mode,lo,hi):
 if mode=='promise':
  if hi<(5+G)**2:return 'pass'
  if lo>(5-G)**2:return 'fail'
 else:
  if hi<=25:return 'pass'
  if lo>25:return 'fail'
  if (5-G)**2<lo<=hi<(5+G)**2:return 'review'
 return 'open'
def old_node(k):
 N=16384;t=8*k+1;j=1
 for b in range(3,15):
  if (j*j-t)%(2<<b):j+=1<<(b-1)
 j=2*min(j%N,(-j)%N);z=32*k+4;i=(z-j*j)//(8*N)
 assert 0<i<N and 0<j<N and 2*i>=N and 16*i<=15*N and 8*N*i+j*j==z
 return i,j
def old_policy(mode,ask,bits=32,paired=True):
 N=16384
 def U(k):return lattice(Q(32*k+4,9*N*N),bits)
 a=ceil((9*N*N*Q(5,8)-4)/32);b=floor((9*N*N*Q(5,6)-4)/32)
 w=Q(32,9*N*N)+(Q(1,1<<bits) if bits else 0)
 assert 2*(Q(32,5)*w)**2<Q(1,1000)**2
 assert w*(37*Q(5001,1000)**2-288)/7/(Q(4999,1000)*Q(5,2))<G
 def cut(k):
  if k==0:return Q(9)
  if k==b-a+2:return Q(16)
  return max(Q(9),min(Q(16),(Q(5,2)/U(b+1-k))**2))
 m=b-a+2

 trace={};epochs=0
 def get(k,epoch):
  nonlocal epochs
  assert 0<k<m
  i,j=old_node(b+1-k)
  if k not in trace:
   trace[k]=[epoch,i,j,ask(i,j)];epochs=max(epochs,epoch)
  return trace[k][-1]
 def locate(axis):
  lo,hi=0,m;d=0
  while hi-lo>1:
   k=(lo+hi)//2;d+=1
   if get(k,d)[axis]>=3:lo=k
   else:hi=k
  return lo,hi,d
 l,r,depth=locate(0)
 if not paired:
  q,t,_=locate(2)
  label=region(mode,cut(l)+cut(q),cut(r)+cut(t))
  return label,sorted(trace.values(),key=lambda x:x[0])
 # Two prices of the complement. The closed cuts may coincide at a tie.
 def lower_index(t):
  lo,hi=0,m
  while hi-lo>1:
   k=(lo+hi)//2
   if cut(k)<=t:lo=k
   else:hi=k
  return lo
 u=lower_index(25-cut(r))
 v=lower_index(25-cut(l))+1
 # At a clipped last cut the previous sentinel can be a logically empty bin.
 # Returning pass/fail here needs an actual threshold in the box or an endpoint proof.
 yl,yh=Q(9),Q(16)
 for k in sorted(set([u,v])):
  if k in (0,m):continue
  if get(k,depth+1)[2]>=3:yl=max(yl,cut(k))
  else:yh=min(yh,cut(k))
 label=region(mode,cut(l)+yl,cut(r)+yh)
 if label=='open':
  assert mode=='promise'
 return label,list(trace.values())

def physical(mode,ask):
 N=1<<(26 if mode=='review'else 25)
 k=int(Q(5,2)*N/Q(3505,1000))
 cache={}
 def at(i,d):
  if i not in cache:cache[i]=[d,i,N//2,ask(i,N//2)]
  return cache[i][-1]
 a=at(k,1);Q0=(Q(5,2)*N/k)**2
 D=[]
 for axis in (0,2):
  if a[axis]>=3:c=Q(7,2);l,h=Q0,Q(16)
  else:c=Q(5,2);l,h=Q(9),Q0
  # Search descending thresholds, with the true parameter endpoints as sentinels.
  lo=0;hi=N;d=1
  while hi-lo>1:
   i=(lo+hi)//2;t=(c*N/i)**2;d+=1
   if t>h:lo=i
   elif t<l:hi=i
   elif at(i,d)[axis]>c:h0=t;hi=i;l=max(l,h0)
   else:lo=i;h=min(h,t)
  assert l<=h
  D.append([l,h])
 z=region(mode,*[sum(s)for s in zip(*D)])
 return z,sorted(cache.values(),key=lambda x:x[0])
