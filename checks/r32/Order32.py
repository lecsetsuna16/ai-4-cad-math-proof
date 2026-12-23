"""Rank before seeing any service answer beyond the seeded failure. No hidden trim here."""
from Design32 import *
def order(d,control):
 r0,r1=[tuple(x)for x in control['old']]
 P=[q for q in legal(d,4)[0]if q!=r0 and 1-q[0]>F(d['rho_um'],C)]
 y=mats(d,r1)
 S=[q for q in P if tests(mats(d,q),y)]
 # Every method uses the same exact common-source prefilter.
 def dist(q,p):return sum((a-b)**2 for a,b in zip(q,p))
 def worst(q):
  v=coeff(d,*q)
  return v[0]+v[1]*d['limit']+abs(v[2])
 near=sorted(S,key=lambda q:(dist(q,r0),q))
 high=sorted(S,key=lambda q:(-worst(q),q))
 gain=sorted(S,key=lambda q:(-coeff(d,*q)[1],q))
 # Eliminate virtual directions that would already have certified an earlier candidate.
 # A ranking device only. Actual zero never prunes the source set.
 norms=[(x,y)for x,y in product(range(-2,3),repeat=2)if max(abs(x),abs(y))==2]
 masks=[(a,b,h)for a,b in norms for h in (F(1,32),F(1,8),F(1,4))]
 rad=F(d['rho_um']+d['reserve_um'],C)
 M={q:set(i for i,(a,b,h)in enumerate(masks)if
     (q[0]-r0[0])*a+(q[1]-r0[1])*b>h*2+rad*(abs(a)+abs(b))) for q in S}
 score={q:margin(d,q,r1)for q in S}
 seen=set();ans=[]
 while len(ans)<min(8,len(S)):
  def rank(q):
   return (-len(M[q]-seen),-min(dist(q,g)for g in ans+[r0]),-score[q],q)
  pick=min((q for q in S if q not in ans),key=rank)
  ans.append(pick);seen.update(M[pick])
 return dict(rho=d['rho_um'],pool=P,qualifying=S,attempts=dict(near=near[:8],peak=high[:8],gain=gain[:8],spread=ans))
def main():
 src=read('Dev32.json')[0];base=read('Mirror32.json')
 rows=[order(dict(src,rho_um=m),base)for m in base['radii_um']]
 write('Orders32.json',rows)
if __name__=='__main__':main()
