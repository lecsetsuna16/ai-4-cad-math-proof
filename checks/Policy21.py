"""Isolated public-prefix policy. This module and its solver dependencies never
read the service, old traces, offline identity, labels or a list of adversaries."""
from Select20 import Select,phi,tiechoose,over
from Static21 import Tight
from Receiver20 import Receiver
from Blind20 import Blind
from Search21 import Search
from Ray21 import F,affine,nm,Verify
from collections import Counter
from time import perf_counter as now
from itertools import combinations
PLANS='BCSQPRF'
def box(x,y):
 return tuple((min(i,j),max(i,j))for i,j in zip(x,y))
def overlap(a,b):return all(max(i,k)<=min(j,l)for (i,j),(k,l)in zip(a,b))
def boxover(a,M):return sum(max(0,2*max(i,-j)-1)**2 for i,j in a)>(2*M)**2
def contain(z,y):return all(a<=r<=b for (a,b),r in zip(z,y))
def detail(v,A,rays,i):
 a=v.point(A,i);r=nm(a,v.M)
 G=[];B=[];same=active=cleared=0;rr=[];gap=0
 for ray in rays:
  b=v.point(ray['end'],i);s=nm(b,v.M)
  c=nm(affine(a,b,F(ray['good'])),v.M)
  d=nm(affine(a,b,F(ray['bad'])),v.M)
  G.append(box(r,c));B.append(box(d,s));rr.append(s)
  same+=int(s==r);active+=int(over(s,v.j['t']));cleared+=int(c!=r)
  gap+=min(v.M,max(abs(u-w)for u,w in zip(s,r)))
 mixed=sum(overlap(x,t)for x in G for t in B)
 ordered=sum(overlap(x,t)for x,t in zip(G,B))
 tails=sum(boxover(t,v.M)for t in B)
 return dict(r=r,rr=rr,G=G,B=B,same=same,cross=mixed,matched=ordered,
             tailreject=tails,clear=cleared,hit=active,gap=gap)
def candidates(v,b,hist):
 if not b.get('rays'):return None
 A=b['anchor'];T=b['rays'];used={k for k,_ in hist}
 table={}
 for i in range(len(v.ids)):
  if i in used:continue
  z=detail(v,A,T,i)
  table[i]=(z['same'],z['cross'],z['matched'],z['clear'],z['tailreject'],z['hit'],z['gap'])
 def score(u):
  same,cross,matched,clear,tail,hit,spread=table[u]
  return cross,matched,-clear,-tail,-hit,-spread,u
 return dict(P=min(table,key=lambda i:(table[i][0],i)),R=min(table,key=score),
    finiteTies=sum(a[0]==min(x[0]for x in table.values())for a in table.values()),
    minSame=min(a[0]for a in table.values()),maxSame=max(a[0]for a in table.values()),
    minCross=min(a[1]for a in table.values()))
def search(j,g,ph,H):
 s=Search(j,g,ph,H);z=s.run()
 if z.get('rays'):z['rank']=candidates(s.ver,z,H)
 return z
def act(j,g,ph,H,method,bank=None):
 # H has index and report only. Bank is keyed within one packet by full prefix.
 s=Blind(j,g,ph)if method=='C'else Select(j,g,ph)
 for i,r in H:s.add(i,r)
 if method=='C':return (*s.pick('C'),None)
 if len(H)>=2 and method=='Q':return tiechoose(s.diag.reshape(-1,3).sum(1),s.used),'ridge',None
 if method=='F'or(method in 'PR' and len(H)>=2):
  key=str(H)
  if bank is None or key not in bank:
   t=now()
   if bank is not None and '_ver' in bank:
    st=Search(j,g,ph,H);st.ver=bank['_ver'];b=st.run()
    if b.get('rays'):b['rank']=candidates(st.ver,b,H)
   else:
    st=Search(j,g,ph,H);b=st.run()
    if bank is not None:bank['_ver']=st.ver
    if b.get('rays'):b['rank']=candidates(st.ver,b,H)
   b['sec']=now()-t
   if bank is not None:bank[key]=b
  else:b=bank[key]
  if b.get('rays'):return b['rank']['P' if method=='P' else 'R'],'finite' if method=='P'else 'band',b
  return (*s.pick(),b)
 return (*s.pick(),None)
class State:
 def __init__(self,j,g,old=False):
  self.j=j;self.g=g;self.hist=[]
  self.proof=Receiver(j,g)
  if not old:self.proof.engine=Tight(j,self.proof.engine.g)
 def add(self,a,r):
  self.hist.append((self.g['addresses'].index(a),r));self.proof.feed(a,r)
 def verdict(self,trusted):
  return self.proof.verdict(trusted)
def response_stats(j,g,b,i,y):
 T=b['rays'];n=len(T);z=detail(Verify(j,g),b['anchor'],T,i)
 return dict(pairs=n,split=n-z['same'],ambiguous=z['cross'],matched=n-z['matched'],
    direct=z['hit'],taildirect=z['tailreject'],clear=z['clear'],
    buckets=sum(contain(x,y)for x in z['B']),keep_bad=sum(tuple(y)==r for r in z['rr']),
    anchor_report=tuple(y)==z['r'],preserved=int(tuple(y)==z['r'])*z['same'])
