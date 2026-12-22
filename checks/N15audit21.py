"""Offline-only N15 checks. Exact Cox rows on the allowed menu, independent of all policies."""
from Check21 import *
from math import gcd
from itertools import combinations
import csv,sys
def rank(cols):
 A=[r[:]for r in cols];n=0
 for j in range(len(A[0])):
  p=next((i for i in range(n,len(A))if A[i][j]),None)
  if p is None:continue
  A[p],A[n]=A[n],A[p]
  for i in range(n+1,len(A)):
   t=A[i][j]/A[n][j]
   A[i]=[x-y*t for x,y in zip(A[i],A[n])]
  n+=1
 return n
def main():
 U=read('Public-20');W=read('Witness-20');L=read('Ledger-21')['jobs'];X=read('Extra-21')
 sets=[];rows=[];info=[]
 if len(sys.argv)>1:
  with open(Path(sys.argv[1])/'N15-20.csv',encoding='utf-8-sig')as f:
   table={(int(r[0]),int(r[2]),int(r[3])):tuple(map(int,r[4:13])) for r in list(csv.reader(f))[1:]}
 for h,Z in W.items():
  if Z['face']!=15:continue
  j=U['jobs'][h];t=j['t'];g=U['geo'][j['geom']]
  q=Audit(j,g)
  XX=[list(map(F,x))for x in Z['xyz']];w=list(map(F,Z['w']))
  w1=w.copy();w1[Z['index']]=F(Z['alt'])
  w2=w.copy()
  for k,a in Z['changed'].items():w2[int(k)]=F(a)
  replies=[];matrix=[];active={};bp=set();direct=set()
  indices=[int(k)for k in Z['changed']]
  same={r['ix'] for k in 'BC' for r in L[h][k]['steps']}
  for i,a in enumerate(g['addresses']):
   d,Y,R=q.co(i);s=[F(y,d*j['unit'])for y in Y]
   b={k:F(u,j['w'][k][1])for k,u,*_ in R}
   active[i]=set(b)
   def evalq(u):
    F0={k:x*u[k]for k,x in b.items()}
    Y=[sum(x*XX[k][p]for k,x in F0.items())/sum(F0.values())for p in [0,1,2]]
    return Y,[round(1000000*(x-y))for x,y in zip(Y,s)]
   r0,r1,r2=[evalq(u)for u in [w,w1,w2]]
   if i in same:
    assert r0[0]==r2[0]
    for u in range(3):matrix.append([b.get(k,F(0))*(XX[k][u]-r0[0][u])for k in indices])
   r=[r0[1],r1[1],r2[1]];replies.append(r)
   if len(sys.argv)>1:assert table[t,*a]==tuple(sum(r,[]))
   if r[0]!=r[1] and r[0]!=r[2]:bp.add(tuple(a))
   if over(r[1],t)and over(r[2],t):direct.add(tuple(a))
   rows.append([t,*a,*sum(r,[])])
  hits=[len(set.union(*(active[r['ix']]for r in L[h][k]['steps'])))for k in 'BC']
  assert hits==[77,133]and len(same)==5 and rank(matrix)==3
  print('case',t,len(replies),hits,len(same),rank(matrix),len(bp),len(direct))
  sets.append((bp,direct))
  for name,d in L[h].items():
   for candidate in [1,2]:
    steps=d['steps'];k=next((m for m,r in enumerate(steps)if replies[r['ix']][candidate]!=r['y']),-1)
    channel=bool(k>=0 and over(replies[steps[k]['ix']][candidate],t))
    info.append([t,name,candidate,k+1,int(channel)])
   print(name,[(v[-2],v[-1])for v in info[-2:]],end=' ')
  print()
  for name,d in X[h].items():
   a=d['i'];assert d['received']==replies[a][0]
   print(name,d['address'],'different/over',[(r!=d['received'],over(r,t))for r in replies[a][1:]],'generated',d['candidates']['status'],d.get('after',{}).get('status'))
 q=len(sets[0][0]&sets[1][0]);r=sets[0][1]&sets[1][1]
 print('intersection',q,r);assert q==96 and len(r)==1
 for n,data,head in [('Menu-21',rows,'tau,u,v,goodX,goodY,goodZ,singleX,singleY,singleZ,cancelX,cancelY,cancelZ'),('Diverge-21',info,'tau,plan,alternative,firstDifferentAtOr0,directRejectAtFirstDifference')]:
  with (P/(n+'.csv')).open('w',encoding='utf8',newline='')as f:
   w=csv.writer(f);w.writerow(head.split(','));w.writerows(data)
if __name__=='__main__':main()
