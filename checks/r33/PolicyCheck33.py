"""Independent whole-history acceptance for the conditional third query at 257 nm."""
from Audit33 import *
def veto(d,group,e):
 a=d['gamma']
 maps=[projection(d,group,s,e)for s in (-a,a)]
 return maps
def main():
 q=read('Policy33.json');d=read('Dev33.json')[0];peak(d)
 e=q['eta'];L,R=q['outer']
 assert e==F(257,1000)and len(q['middle'])==2
 # Independently verify geometric signs and the entire registered grid location of each point.
 G=[]
 for c in q['middle']:
  p=[L,c,R];G.append(veto(d,p,e))
  for j,x in enumerate(p):
   assert safe(d,x)and all((u*16).denominator==1 for u in x)
   for r in corners(d,x):
    assert r[1]>0
    for v in [-d['nuisance'],d['nuisance']]:
     a=r[2]+r[4]*v;b=r[3]+r[4]*v
     assert [(a>0 and b==0),(a<0 and b>0),(a==0 and b<0)][j]
 rules={(a,b):v for a,b,*v in q['table']};assert len(rules)==len(q['table'])
 possible=set();w=d['s_limit'];m=d['nuisance'];g=d['gamma']
 for low,high in [(-w,-g),(g,w)]:
  P=[]
  for x in [L,R]:
   t=[rng(corners(d,x),s,u,v,e)for s,u,v in product((low,high),(-m,m),(-m,m))]
   P.append(range(min(l for l,h in t),max(h for l,h in t)+1))
  possible.update(product(*P))
 assert possible==set(rules)
 checks=[]
 for (a,b),rule in sorted(rules.items()):
  j=rule[1]if rule[0]=='read'else 0
  P,N=G[j]
  high=max([r for k,r,t in P if a<=k and b<=t],default=-9)
  low=min([r for k,r,t in N if a>=k and b>=t],default=9)
  if rule[0]=='read':
   assert high<=rule[2]<low
  elif rule[0]=='pass':assert low==9
  else:assert rule[0]=='reject'and high==-9
  checks.append([a,b,high,low])
 print('PASS',len(checks),'outer histories',sum(v[0]=='read'for v in rules.values()),'require third on this plan')
 write('PolicyAudit33.json',checks)
if __name__=='__main__':main()
