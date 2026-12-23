"""Lower bounds from a finite subset of actual legal sources. No coverage extrapolation."""
from Design32 import *
from functools import lru_cache
def games(d,b,n,both=False):
 # More permissive instrument: give the centered trim for free.
 N=2**b
 P=[(F(i,N),F(j,N))for i,j in product(range(1,2*N),range(1,N))if i!=N]
 s0=[-d['gamma'],Z,F(1,100000),d['gamma']]
 ts=[F(i,n)for i in range(-n,n+1)]
 idx=range(len(s0)*len(ts))
 full=(1<<len(idx))-1
 masks=[((1<<len(ts))-1)<<(i*len(ts)) for i in range(4)]
 # signatures ignore reply names, keeping all actual replies for existence.
 stim={}
 for p in P:
  R=row(d,p)
  v={}
  for j,s in enumerate(s0):
   for k,(l,h,a,e)in codes(R,s).items():
    la=(l[0]+1)*n;ha=(h[0]+1)*n
    x=-((-la.numerator)//la.denominator)+int(la.denominator==1 and not a)
    y=ha.numerator//ha.denominator-int(ha.denominator==1 and not e)
    if x<=y:v[k]=v.get(k,0)|(((1<<(y-x+1))-1)<<(j*len(ts)+x))
  sig=tuple(sorted(set(v.values())))
  stim[sig]=p
 # x=1 is identically code 5 at the allowed error budget
 def clash(r):
  a,b,c,e=masks
  return bool(r&a and r&(c|e)or r&b and r&e)
 T=list(stim)
 @lru_cache(None)
 def possible(r,budget):
  if not clash(r):return ()
  if not budget:return None
  for j,g in enumerate(T):
   if all(possible(r&v,budget-1)!=None for v in g):return j
  return None
 def first_fixed(k):
  # A trace after a fixed prefix is retained exactly when its shared candidate mask has a conflict.
  cache=set()
  def rec(rs,avail,k):
   if not rs:return ()
   if k==0:return
   rs=tuple(sorted(rs))
   key=(rs,avail,k)
   if key in cache:return
   cache.add(key)
   for j in range(avail,len(T)):
    nexts={v&r for r in rs for v in T[j]if clash(v&r)}
    t=rec(nexts,j+1,k-1)
    if t!=None:return (j,)+t
  return rec([full],0,k)
 a=[possible(full,k)for k in [1,2,3]]
 f=first_fixed(3)
 return dict(n=n,points=len(P),sources=len(idx),signatures=len(T),adaptive=a,states=possible.cache_info().currsize,fixed3=[stim[T[i]]for i in f]if f else None)
if __name__=='__main__':
 z=read('Dev32.json')[1]
 out=[]
 for n in (10,):
  log=games(z,4,n);print(log,flush=True);out.append(log)
  if log['adaptive'][-1]==None:break
 write('Depth32.json',out)
