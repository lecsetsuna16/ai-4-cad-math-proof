"""Finite lower family, pricing for control slots. Exact weighted hitting by DP.
All endpoints share the 289 ideal replies and the normalized weights."""
from Kernel22 import *
from functools import lru_cache
def depth(q,x):
 if x==q:return None
 assert 0<=x<1 and 0<=q<1
 a,b=0,1
 def sep(k):return (x.numerator<<k)//x.denominator!=(q.numerator<<k)//q.denominator
 while not sep(b):a=b;b=b*2
 while b>a+1:
  k=(a+b)//2
  if sep(k):b=k
  else:a=k
 return b
def solve(T,startup=0,layer=1):
 # Row t is a candidate; column j is a field. Threshold depth None means forever equal.
 n=len(T);full=(1<<n)-1;A={}
 for j,C in enumerate(zip(*T)):
  for k in sorted(set(C)-{None}):
   M=sum(1<<i for i,d in enumerate(C)if d is not None and d<=k)
   a=(startup+layer*k,j,k)
   if M not in A or a<A[M]:A[M]=a
 goals=[(m,v)for m,v in A.items() if not any(m!=o and (m|o)==o and w[0]<=v[0] for o,w in A.items())]
 by=sorted([[i,[b for b in goals if b[0]>>i&1]] for i in range(n)],key=lambda t:len(t[1]))
 @lru_cache(None)
 def opt(s):
  if not s:return 0,[]
  L=next(t for i,t in by if s>>i&1)
  best=(10**12,[])
  for m,(v,j,k)in L:
   if v>=best[0]:continue
   price,sub=opt(s&~m)
   best=min(best,(price+v,[(j,k)]+sub))
  return best
 v,Q=opt(full)
 assert len(Q)==len(set(j for j,k in Q))
 assert all(any(t[j]is not None and t[j]<=d for j,d in Q)for t in T)
 return dict(price=v,actions=Q,states=opt.cache_info().currsize)
def estimates(C,z,info,rs):
 A=C.physical(z);X,W=A
 # Applying the max-volume columns. Each omitted component is a combination
 # of two with coefficients of absolute value <=1.
 wmin=min(W)
 assert wmin>0
 D=[C.M*F(6,5)*s for s in SID]
 gamma=F(info['gamma_nm'])
 limits={}
 for key,m in [('given',wmin),('allW',min(F(l,C.j['wscale']) for l,_,_ in C.j['w']))]:
  k=0
  while norm2(D)>=(gamma*m*(1<<k))**2:k+=1
  limits[key]=dict(minimum_weight_lower=m,depth_sufficient=k,payload=42*k)
 return limits
def main():
 inputs=readj('Kernel-22.json');details={};out=[];witness=[]
 for name,m in product(['row','thin'],META):
  C=Case(m);M=C.M
  r=inputs[str(M)][name];s=F(r['s']);X,W=shiftbase(C,s,list(map(F,r['shift_nm'])))
  N,rs,J=kernels(C);cost=[];full={}
  for i in range(7):
   R=[];raw=[]
   for a in range(3):
    table=[]
    for v in r['alternatives']:
     if v['row']!=i or v['axis']!=a:continue
     D=[]
     for l in range(19):
      j=19*i+l
      x=X[j][a];delta=F(v['step_nm'])*N[v['omitted']][l]/(10**6*W[j])
      D.append(depth(slot(C,j,a,x),slot(C,j,a,x+delta)))
     assert D[v['omitted']]is None
     table.append(D);witness.append(dict(family=name,tau_nm=M,i=i,axis='XYZ'[a],omitted=v['omitted'],
             **{'j'+str(j):d for j,d in enumerate(D)}))
    assert len(table)==19
    cost.append(solve(table));raw.append(dict(opt=cost[-1],matrix=table));R.extend(table)
   full[i]=dict(scalar=raw,vector=solve(R),vector_header=solve(R,8,3))
  scalar=sum(p['price']for p in cost)
  vector=sum(r['vector']['price']for r in full.values())*3
  extra=sum(r['vector_header']['price']for r in full.values())
  bounds=estimates(C,s,r,rs)
  details[str(M)+'-'+name]=dict(fixed_and_adaptive_scalar=scalar,vector=vector,vector_header=extra,rows=full,bounds=bounds)
  out.append(dict(family=name,tau_nm=M,bank_size=400,scalar_bits_min=scalar,vector_payload_min=vector,
     vector_plus_8_per_pole_min=extra,scalar_fields=sum(len(q['actions'])for q in cost),
     vector_fields=sum(len(q['vector']['actions'])for q in full.values()),knownW_k=bounds['allW']['depth_sufficient'],
     full_family_upper= bounds['allW']['payload']))
  print(out[-1],flush=True)
 save('SlotCosts-22.json',details);csvout('Slots-22.csv',witness);csvout('BitRange-22.csv',out)
if __name__=='__main__':main()
