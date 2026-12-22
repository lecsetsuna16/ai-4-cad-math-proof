"""Synthesize a short local address for a required classifier cut.
No truth, unknown hole centre, sample log, or hidden compatibility relation used."""
from Exact30 import *
def requirements(K):
 return [min(limit(peak(c),K[0]),limit(R,K[1]))for c in(H,F(3,8))]
def native(existing,K,w,c):
 for p in range(1,6):
  N=1<<p
  for row,box in enumerate(existing):
   for i,j in product(range(1,N),repeat=2):
    x,y=local(box,[F(i,N),F(j,N)])
    h=int(x>=1)
    if not legal(x,y,c,[F(1,16)]*3):continue
    q=B(x-h,y)
    f=dis(q,K[h],w)
    if f.denominator==2 and f.numerator%4==1:return [p,row,i,j,x,y,f]
def compile_cuts(K):
 # Robust to both hole centres. Keep a clear horizontal channel and a left guard.
 # Enumerate native dyadic positions in the lower-right rectangle *created* by two cuts.
 wc,ws=requirements(K);count=0;found=[]
 for den in range(2,129):
  for num in range(1,den):
   if gcd(num,den)!=1:continue
   x=F(num,den)
   for j in range(1,10,4):
    q=F(j,2)/(ws*(K[0]-F(j,2))+F(j,2))
    z=root(1-q/(x*(1-x)));count+=1
    if z is None:continue
    y=(1-z)/2
    for p in range(1,6):
     N=1<<p
     for i in range(1,N):
      a=(N*x-i)/(N-i)
      if not 0<a<F(1,20):continue
      for l in range(1,N):
       b=N*y/l
       if F(3,16)<b<R:
        assert dis(B(x,y),K[0],ws)==F(j,2) and round(F(j,2))==j//2
        found.append((p,den,a,b,i,l,x,y,j))
 need(found,'template unproved')
 p,d,a,b,i,l,x,y,j=min(found)
 corners=[(O,a,O,b),(a,A,O,b),(O,A,b,H),(O,A,H,A),(A,F(2),O,A)]
 direct=native(corners,K,wc,H)
 assert direct
 # Find a trusted membership query using a separate pre-agreed physical address pool.
 J=None
 for e in range(1,6):
  N=1<<e;L=[F(1,16)]*3
  J=next(([e,r,s]for r,s in product(range(1,N),repeat=2)if
    legal(F(r,N),F(s,N),H,L)!=legal(F(r,N),F(s,N),F(3,8),L)),None)
  if J:break
 assert J
 return dict(cuts=[a,b],p=p,addr=[i,l],physical=[x,y],half=F(j,2),thresholds=[wc,ws],
             square_tests=count,feasible=len(found),center=direct,J=J)
def obstruction(w,K):
 out=[]
 for cost in K:
  row=[]
  for j in range(1,10,2):
   t=F(j,2);q=t/(w*(cost-t)+t)
   assert dis(q,cost,w)==t
   row.append(q)
  out.append(row)
 return out
def all_nondyadic(table):return all(q.denominator&(q.denominator-1)for a in table for q in a)
def main():
 K=[F(24),F(20)];plan=compile_cuts(K);w,v=plan['thresholds']
 plan['old_single']=obstruction(limit(peak(H),K[0]),K[:1])
 plan['shifted']=obstruction(v,K)
 assert all_nondyadic(plan['old_single'])and all_nondyadic(plan['shifted'])
 assert w==1 and v==F(49,57)
 dump('Gate30.json',plan)
 print(plan)
from math import gcd
if __name__=='__main__':main()
