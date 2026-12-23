"""Same hardware comparisons. A physical point is not a face ID.
At native p=3 the entire tables are searched. High b comparisons for the two hand sites only.
"""
from Robust31 import *
from Audit31 import five,six
def quantize(q,b):
 if b==None:return q
 return tuple(F(round(x*2**b),2**b)for x in q)
def scan(Z,pool,i,b):
 out=[]
 for p in pool:
  (x,y)=quantize(p,b)
  if not safe(Z,(x,y),[0,1]):continue
  h=signed(Z,i,'hard',x,y)
  if h:out.append((h['slack'],[x,y],h['cut']))
 return dict(distinct=len({tuple(quantize(q,b))for q in pool}),safe_hits=len(out),best=max(out)if out else None)
def native(p,T):
 n=2**p
 return [(l+(r-l)*i/n,s+(t-s)*j/n) for l,r,s,t in T for i,j in product(range(1,n),repeat=2)]
def main():
 Z=load('Dev31.json')[0]
 low=(F(23,88),F(57,299));old=[(H,F(3,4)),low];repair=[(F(1,4),F(5,6)),low]
 rows=[];retained=[[],[]]
 for b in [None,6,7,8,9,10,11,12,13,14,15,16,17,18,24,34]:
  methods={}
  for name,p in [('old',old),('manual',repair)]:
   methods[name]=[scan(Z,[q0],i,b)for i,q0 in enumerate(p)]
  if b and b<=18:
   for i,q0 in enumerate(repair):retained[i].append(quantize(q0,b))
   methods['keep']=[scan(Z,l,i,b)for i,l in enumerate(retained)]
  if b==None or 6<=b<=11:
   for name,boxes in [('5faces',five),('6faces',six)]:
    pts=native(3,boxes)
    methods[name]=[scan(Z,pts,i,b)for i in [0,1]]
  if b in (7,8,9):
   for name,boxes in [('5faces_d4',five),('6faces_d4',six)]:
    pts=native(4,boxes)
    methods[name]=[scan(Z,pts,i,b)for i in [0,1]]
  rows.append([b,methods])
  print(b,' '.join(k+'='+','.join(str(v['safe_hits'])for v in a)for k,a in methods.items()))
 # Finite-precision failure even far from boundaries under large additive errors.
 w1,w2=strip(Z,1,'hard')
 slope=F(24)*F(3,16)*F(20,19)**2
 assert slope*(w2-w1)<2*F(12,10000)
 dump('Baseline31.json',dict(rows=rows,shifted_difference_bound=slope*(w2-w1)))
if __name__=='__main__':main()
