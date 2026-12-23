"""Exact oriented dominance test. Greedy on finite probes, then add a genuine gap
in this certificate (not necessarily a genuine common history).
"""
from Design32 import *
def inside(v,u):return (u[0]<v or u[0]==v and u[2])and(v<u[1]or v==u[1]and u[3])
def opt(a,t,want=max):
 return want(k for k,h in a.items()if inside((t,Z),h))
def atoms(mm):
 e=sorted(set([O,-O]+[t[0]for m in mm for g in m.values()for t in g[:2]]))
 return sorted(e+[(x+y)/2 for x,y in zip(e,e[1:])])
def gap(D,subset):
 for h in range(0,len(D[subset[0]]),2):
  for u in atoms([D[q][h]for q in subset]):
   lo,hi=-O,O;lc=hc=True
   for q in subset:
    a=opt(D[q][h],u)
    # For s=0+ use limit code at each fixed t', not a moving epsilon. 
    row=D[q][h+1]
    options=[v for k,v in row.items()if k<=a]
    if not options:lo,hi=O,-O;break
    # Lower limits for low-code feasibility: must strictly meet upper half-cell at s=0 for 0+.
    if q[0]<1:
     t=min(v[0] for v in options);bound=t[0]
     closed=(t[1]<0 or t[1]==0 and any(v[0]==t and v[2]for v in options))
     if bound>lo:lc=closed;lo=bound
     elif bound==lo:lc=lc and closed
    else:
     t=max(v[1]for v in options);bound=t[0]
     closed=(t[1]>0 or t[1]==0 and any(v[1]==t and v[3]for v in options))
     if bound<hi:hc=closed;hi=bound
     elif bound==hi:hc=hc and closed
    if lo>hi:break
   if lo<hi or lo==hi and lc and hc:return h,u,(lo+hi)/2
def stronger(d,qs):
 # For the strict right limit, treat the high source at zero with moving t'.
 # Requiring no ordered collision in the germ is conservative and exact for a finite family.
 m={q:mats(d,q)for q in qs}
 for h in range(0,len(m[qs[0]]),2):
  for u in atoms([m[q][h]for q in qs]):
   left,right=(-O,Z),(O,Z);p=r=True
   for q in qs:
    k=opt(m[q][h],u)
    v=[s for n,s in m[q][h+1].items()if n<=k]
    if not v:left,right=(O,Z),(-O,Z);break
    a=min(o[0]for o in v);b=max(o[1]for o in v)
    pl=any(o[2]and a==o[0]for o in v);pr=any(o[3]and b==o[1]for o in v)
    if a>=left:p=pl and (a>left or p);left=a
    if b<=right:r=pr and (b<right or r);right=b
   if left<right or left==right and p and r:return False
 return True
def covers(D,q,trial):
 h,u,v=trial
 return opt(D[q][h],u)<opt(D[q][h+1],v,min)
def generate(d,b):
 L,R=legal(d,b);P=L+R
 D={q:mats(d,q)for q in P}
 trials=[(i,F(x,4),F(y,4))for i in range(0,len(levels(d)),2)for x,y in product(range(-4,5),repeat=2)]
 pool={q:sum(1<<j for j,c in enumerate(trials)if covers(D,q,c))for q in P}
 add=[]
 for rep in range(64):
  todo=(1<<len(trials))-1;group=[]
  while todo:
   pick=max(P,key=lambda q:(todo&pool[q]).bit_count())
   if not todo&pool[pick]:return {'absent':trials[(todo&-todo).bit_length()-1]}
   group.append(pick);todo&=~pool[pick]
  bad=gap(D,group)
  if bad==None:
   for p in group[::-1]:
    trial=[q for q in group if q!=p]
    if trial and not gap(D,trial):group=trial
   return dict(queries=group,extra=add,strong=stronger(d,group))
  assert bad not in trials
  for q in P:
   if covers(D,q,bad):pool[q]|=1<<len(trials)
  trials.append(bad);add.append(bad)
 return {'budget':len(add)}
def main():
 d=read('Dev32.json')
 rows=[]
 for i,b in [(0,3),(1,3),(1,4)]:
  z=generate(d[i],b)
  print(i,b,z.get('queries'),z.get('absent'),len(z.get('extra',[])),z.get('strong'))
  rows.append(z)
 write('Cover32.json',rows)
if __name__=='__main__':main()
