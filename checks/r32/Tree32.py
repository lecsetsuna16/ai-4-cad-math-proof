"""Adaptive decision diagram using monotone endpoint outer certificates at every history."""
from Cover32 import *
from functools import lru_cache
def common(m,n):
 if m==None or n==None:return
 v=intersect(m,n)
 if v:
  a,b=v
  return a,b,all(a>x[0]or x[2]for x in [m,n]),all(b<x[1]or x[3]for x in [m,n])
def union_ray(M,k,even):
 V=[v for j,v in M.items() if (j>=k if even else j<=k)]
 if not V:return
 a=min(x[0]for x in V);b=max(x[1]for x in V)
 return a,b,any(x[0]==a and x[2]for x in V),any(x[1]==b and x[3]for x in V)
def pre(d,q):
 m=mats(d,q)
 L,U=[codes(row(d,q),s)for s in [-d['limit'],d['limit']]]
 first,last=min(L),max(U)
 return {k:tuple(union_ray(M,k,i%2==0)for i,M in enumerate(m))for k in range(first,last+1)}
def action(st):
 if len(st)==2:
  a,b=st
  return 'pass' if not b else 'reject'if not a else None
 a,c,b,e=st
 return 'pass' if not c else 'reject'if not b else 'review'if not a and not e else None
def tree(d,P,depth):
 V=[pre(d,q)for q in P]
 @lru_cache(None)
 def rec(state,left,subset):
  end=action(state)
  if end:return end
  if not left:return None
  for i in subset:
   out={}
   for k,h in V[i].items():
    child=tuple(common(x,y)for x,y in zip(h,state))
    if child==state:break
    if all(x is None for x in child):continue
    ans=rec(child,left-1,tuple(x for x in subset if x!=i))
    if ans==None:break
    out[k]=ans
   else:return dict(q=P[i],children=out)
  return None
 return rec((((-O,Z),(O,Z),True,True),)*len(levels(d)),depth,tuple(range(len(P))))
def main():
 data=read('Dev32.json');covers=read('Cover32.json')
 reports=[]
 for i,b,k in [(0,3,2),(1,4,3)]:
  d=data[i]
  original=read('Results32.json')[0]['xy'] if i==0 else covers[2]['queries']
  P=[tuple(u)for u in original]
  for r in [0,1,2,3]:
   pool=P+sorted(set(q for q in sites(d,b) if abs(q[0]-1)>=1-F(r,2**b))-set(P))
   t=tree(d,pool,k)
   print(i,b,len(pool),bool(t),flush=True)
   if t:break
  reports.append(t)
 write('Tree32.json',reports)
if __name__=='__main__':main()
