"""Two first queries and a conditional choice; no access to lower witnesses."""
from Discover33 import *
from functools import lru_cache
AL=range(-6,7)
def front(d,site,P,e):
 x,y,z,i,j=P;g=d['gamma'];W=d['nuisance']
 result=[]
 for s in (-g,g):
  A=leaf(site[x],s,0,i,W,e);B=leaf(site[z],s,1,j,W,e)
  D={}
  for h,U in A.items():
   for r,V in B.items():
    t=mid(site[y],s,i,j,e,U,V)
    D[h,r]=t
  result.append(D)
 P,N=result
 @lru_cache(None)
 def limits(k,r):
  a=max((t[1]for (l,m),t in P.items()if k<=l and r<=m),default=-8)
  z=min((t[0]for (l,m),t in N.items()if l<=k and m<=r),default=8)
  return a,z
 return limits
def act(T,k,r):
 a,b=T(k,r)
 if a<-6 and b>6:return ['invalid']
 if a<-6:return ['reject']
 if b>6:return ['pass']
 if a<b:return ['read',a]
def solve(d,choice,e):
 p,q,r,i,j=choice['plan']
 p,q,r=map(tuple,(p,q,r))
 S=probes(d,choice['b'])
 M=[x for x,s,t in groups(d,S)[1]if (s,t)==(-i,-j)]
 comp={x:front(d,S,(p,x,r,i,j),e)for x in M}
 U=set()
 for lo,hi in [(-d['s_limit'],-d['gamma']),(d['gamma'],d['s_limit'])]:
  bounds=[]
  for xy in (p,r):
   A=[val(t,s,u,v)for t,s,u,v in product(S[xy],[lo,hi],[-d['nuisance'],d['nuisance']],[-d['nuisance'],d['nuisance']])]
   bounds.append(range(round(min(A)-e),round(max(A)+e)+1))
  U.update(product(*bounds))
 pool={x:{(a,b)for a,b in U if act(f,a,b)!=None}for x,f in comp.items()}
 for n in (1,2,3):
  for T in combinations(M,n):
   if set.union(*(pool[v]for v in T))!=U:continue
   table=[]
   for a,b in sorted(U):
    m=next(x for x in T if (a,b)in pool[x])
    g=act(comp[m],a,b)
    if g[0]!='invalid':table.append([a,b,g[0]]+([T.index(m),g[1]] if len(g)>1 else []))
   return dict(outer=[p,r],middle=T,eta=e,table=table,proposed=len(M))
 raise ValueError('no registered policy')
def main():
 d=read('Dev33.json')[0];C=read('Choice33.json')[0][-1]
 obj=solve(d,C,F(257,1000))
 print(obj)
 write('Policy33.json',obj)
if __name__=='__main__':main()
