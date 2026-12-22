"""Fixed-public baselines and an independent costed two-source replay.
The finite static table is fixed before any replies. No sources enter choose().
"""
from Discover28 import *
from Chart28 import index,address,read_plan
from Policy28 import probe
from Bench28 import oracle
from Lower28 import combos
from Joint28 import vertex_bounds,decisions
from collections import Counter
def points(M,menu):
 if menu=='ordinary':
  return [((2048*i,2048*j),(F(i,16),F(j,16)))for i,j in product(range(1,16),repeat=2)if 4*j>=i]
 P=read_plan(M.name)
 return [(a,address(P,*a)) for h,B in enumerate(P['bands'])for k in range(101)for a in [index(P,h,B['C']*P['K']*k//100)]]
def choose(M,menu,rule):
 data=points(M,menu)
 R={i:[val(g,*q)/val(M.d,*q)for g in M.cols]for i,q in data}
 d=M.n;A=[];orth=[];cov=[[F(0)]*d for i in range(d)]
 def project(v):
  p=v[:]
  for a in orth:
   t=dot(p,a)/dot(a,a);p=[r-s*t for r,s in zip(p,a)]
  return p
 while len(A)<18:
  if len(A)<d:
   # Exact row-pivoted Gram-Schmidt in the original nm coordinates.
   D={k:project(v)for k,v in R.items()if k not in A}
   key=max(D,key=lambda k:dot(D[k],D[k]))
   assert dot(D[key],D[key])>0
   orth.append(D[key])
  else:
   T=inv(cov);q=[dot(a,M.c)for a in T]
   def score(k):
    v=R[k];x=1+dot(v,[dot(a,v)for a in T])
    return x if rule=='volume' else dot(q,v)**2/x
   key=max((k for k in R if k not in A),key=score)
  A.append(key)
  for j,l in product(range(d),repeat=2):cov[j][l]+=R[key][j]*R[key][l]
 assert len(rref([R[a]for a in A])[1])==d
 return dict(points=[list(q)for q in A],rank=d,value=dot(M.c,[dot(a,M.c)for a in inv(cov)]),pool=len(R))
def pair(name):
 if name=='B':return [[-2*gamma,F(0),F(0)],[-38*gamma,20*gamma,F(0)]]
 return [combos(e,10*gamma,0,F(20,3)*gamma+e)for e in (-gamma,gamma)]
def main():
 bank={}
 for name in ['B','C1','C2']:
  M=model(name);P=read_plan(name)
  result={menu:{r:choose(M,menu,r)for r in ['volume','target']}for menu in ['ordinary','active']}
  X=pair(name);assert dot(M.c,X[0])<=-gamma and dot(M.c,X[1])>=gamma
  assert all(all(abs(t)<=z for t,z in zip(x,M.box)) for x in X)
  for menu in result:
   rows=points(M,menu)
   def value_at(q,x):return round((val(M.base,*q)+dot([val(g,*q)for g in M.cols],x))/val(M.d,*q))
   eq={k:value_at(q,X[0])==value_at(q,X[1])for k,q in rows}
   for row in result[menu].values():
    row['pair_differences']=sum(not eq[tuple(k)]for k in row['points'])
   result[menu]['cuts_any']=sum(not b for b in eq.values())
  logs=[]
  for x in X:
   label,log,pack=probe(P,oracle(P,M,x))
   assert label in decisions(vertex_bounds(name,pack))
   rows=[l[1:]for l in log]
   # Delete two records without assuming the real source coefficients.
   short=next((list(xx)for xx in combinations(pack,2)if label in decisions(vertex_bounds(name,xx))),None)
   if not short:short=next((list(xx)for xx in combinations(rows,2)if label in decisions(vertex_bounds(name,xx))),None)
   assert short is not None
   interval=vertex_bounds(name,short)
   logs.append(dict(source=x,log=log,decision=label,retained=pack,two=short,bounds=interval))
  diff=next(i for i,(a,b)in enumerate(zip(*[s['log']for s in logs]),1)if a!=b)
  bank[name]=dict(baselines=result,paths=logs,first_split=diff)
  print(name,[(m,r,result[m][r]['rank'],round(float(result[m][r]['value']),7),result[m][r]['pair_differences'])for m in result for r in ['volume','target']],result['active']['cuts_any'],'split',diff,'packets',[a['two']for a in logs])
 dump('Contrast-28.json',bank)
if __name__=='__main__':main()
