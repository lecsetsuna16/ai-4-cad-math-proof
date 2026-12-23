"""Separate exhaustive counting and baselines. Uses the original solver only as an evaluator."""
from Discover33 import *
def main():
 z=read('Dev33.json')[0];d=probes(z,4)
 G,M,U=groups(z,d)
 mask={p:0 for p in d}
 for j,points in enumerate([G[0],M,G[1]]):
  for p,*_ in points:mask[p]=1<<j
 exhaustive=survive=0
 first=None
 for a,b,c in combinations(d,3):
  exhaustive+=1
  if mask[a]|mask[b]|mask[c]==7:
   survive+=1
   if first==None:first=[a,b,c]
 r=read('Choice33.json')[0][-1]
 assert (exhaustive,survive)==(r['all_triples'],r['examined'])
 gen,test,_=optimizer(z,d)
 gain=sorted(d,key=lambda x:(-poly(z,*x)[1],x))[:3]
 selected=sorted(d,key=lambda x:(-sum(abs(w)for w in poly(z,*x)[2:]),x))[:3]
 unif=[]
 for x in [F(1,4),H,F(3,4)]:
  p=min(d,key=lambda v:((v[0]-x)**2+(v[1]-H)**2,v))
  unif.append(p)
 out=[]
 for name,q in [('first',first),('uniform',unif),('gain',gain),('nuisance',selected),('certified',list(map(tuple,r['plan'][:3])))]:
  res=dict(name=name,xy=q,types=[mask[x]for x in q])
  if (mask[q[0]]|mask[q[1]]|mask[q[2]])!=7:
   res.update(outcome='two support classes at most')
  else:
   a=sorted(q,key=lambda p:mask[p]);P=next(p for p in gen()if list(p[:3])==a)
   m=test(P,z['eta_um'])
   res.update(outcome='same code' if m else 'separated',code=m,ordered=a)
   if not m:res['pm']=boost(P,test,z)
  print(res)
  out.append(res)
 write('Comparisons33.json',dict(all=exhaustive,after_sign=survive,menus=out))
if __name__=='__main__':main()
