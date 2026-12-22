"""Offline controlled cases. No reference key or answers needed."""
from Discover28 import *
from Policy28 import *
import gzip,csv
from collections import Counter
def sources(M):
 if M.name=='B':
  Z=get('Truth-27.json')
  return [[F(i)-a for i,a in zip(row,M.mid)]for x in ['B','holdout'] for row in Z[x]]
 cases=[list(t)for t in product(*[(-x,x)for x in M.box])]
 for row in product((-1,0,1),repeat=3):
  x=[F(i,1250) for i in row]
  for k in (-2,-1,F(-1,2),0,F(1,2),1,2):cases.append(x+[k*gamma-sum(x)])
 return cases
def oracle(P,M,x):
 def read_at(i,j):
  a,b=address(P,i,j)
  f=(val(M.base,a,b)+dot([val(c,a,b)for c in M.cols],x))/val(M.d,a,b)
  return [round(f),0,0]
 return read_at
def run():
 bank={};out=[]
 for name in ['B',*get('R28_public.json')['columns']]:
  P=read_plan(name);M=model(name);S=sources(M)
  bank[name]=S
  if P==None:print(name,'no chart');continue
  stats=Counter()
  for i,x in enumerate(S):
   assert all(abs(a)<=b for a,b in zip(x,M.box))
   e=dot(M.c,x);lab,log,pack=probe(P,oracle(P,M,x))
   assert lab=='pass'and e<=0 or lab=='fail'and e>0 or lab=='review'and abs(e)<gamma
   stats[lab,len(log),len(pack)]+=1
   out.append(dict(family=name,case=i,decision=lab,log=log,packet=pack))
  print(name,len(S),sum(t[1]*n for t,n in stats.items()),dict(stats))
 dump('Sources-28.json',bank)
 (D/'Log-28.json.gz').write_bytes(gzip.compress(json.dumps(out,default=str,separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':run()
