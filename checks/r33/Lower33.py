"""Full fixed menu lower bound. Recompute every code from physical boxes."""
from Audit33 import *
from math import comb
from itertools import combinations_with_replacement
def main():
 d=read('Dev33.json')[0];z=read('Obstacles33.json');e=z['e']
 qgrid=[p for p in grid(16)if safe(d,p)];C=[corners(d,p)for p in qgrid]
 assert 0<d['eta_um']<e and len(C)==174
 V=z['origins']
 for a in attack(d):V.append([(v['s'],v['u'],v['v'])for v in a['origins']])
 masks=[0]*len(C);hist=[]
 for j,(x,y)in enumerate(V):
  assert x[0]==-d['gamma'] and y[0]==d['gamma']
  assert max(abs(u)for w in [x,y]for u in w[1:])<=d['nuisance']
  m=0
  for i,R in enumerate(C):
   l,h=rng(R,*x,e);a,b=rng(R,*y,e)
   if max(l,a)<=min(h,b):masks[i]|=1<<j;m+=1
  hist.append(m)
 tally=[0]*len(V)
 for p,q,r in combinations_with_replacement(masks,3):
  t=p&q&r
  assert t
  tally[(t&-t).bit_length()-1]+=1
 assert sum(tally)==comb(len(C)+2,3)
 print('PASS triples with repeats',sum(tally),'sources',len(V),'distinct masks',len(set(masks)))
 write('Lower33.json',dict(e=e,common_addresses=hist,assigned=tally,n=len(C),triples=sum(tally),pairs=len(V)))
if __name__=='__main__':main()
