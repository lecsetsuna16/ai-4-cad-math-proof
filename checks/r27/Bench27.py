"""Offline fixtures and source services. Selectors have no access to these lists."""
from Probe27 import *
from Project27 import ask_A,read_A,uv
from itertools import product
from collections import Counter
import csv,gzip
def truthB(z):return dot((1,2,1),z)
def test(label,t,sq=False):
 a,b,c=((5-G)**2,25,(5+G)**2)if sq else(5-G,5,5+G)
 return label=='pass'and t<=b or label=='fail'and t>b or label=='review' and a<t<c
def trials():
 A=json.loads((D/'R27_mixed.json').read_text())
 B=json.loads((D/'R27_single.json').read_text())
 return [(F(t['x']),F(t['y']))for t in A['cases']],[list(map(F,t['source']))for t in B['cases']]
def callA(x,y):
 def query(i,j):
  u,v=uv(i,j);assert v>=u/4
  return [round(u*((312-12*u)*x-(91+34*u)*y)/325),0,
    round(v*((91+34*v)*x+(312-12*v)*y)/325)]
 return query
def callB(P,x,y,z):
 def query(i,j):
  a,b=address(P,i,j)
  return [round(a*x+a*(a+b)*y+b*z),0,0]
 return query
def boundary(P):
 A=[list(t)for t in product(*BOX)]
 for y in [F(-1,100),F(1,100),F(0),F(1,100000)]:
  for z in [F(97,50),F(2),F(103,50)]:
   for h in [-1,F(-1,2),0,F(1,2),1]:
    A.append([5+h*G-z-2*y,y,z])
 # Force the very first observation of the primary plan to lie on a half step.
 low=floorcut(P,0,-Y);high=floorcut(P,0,Y)+1
 q,_=place(P,0,(low+high)//2)
 u,v=address(P,*q)
 x=(P['bands'][0]['t']-2*v)/u
 A.append([x,F(0),F(2)])
 assert callB(P,*A[-1])(*q)==[0,0,0]
 # Force a 4.5 nm tie in the second window, a sample around the gate.
 q,_=place(P,1,floorcut(P,1,F(0)))
 u,v=address(P,*q);x=(P['bands'][1]['t']-2*v)/u
 A.append([x,F(0),F(2)])
 assert callB(P,*A[-1])(*q)==[4,0,0]
 assert all(l<=v<=h for item in A for v,(l,h)in zip(item,BOX))
 return A
def save(n,r):(D/n).write_text(json.dumps(r,default=str,indent=1)+'\n',encoding='utf8')
def run():
 A,B=trials();extra=boundary(fetch())
 history=[];rows=[];pack=[]
 save('Truth-27.json',dict(A=A,B=B,holdout=extra))
 for name,k,S in [('A','A',A),('B','14-100000',B),('B','15-10000',B),('B','17-10000',B),('holdout','15-10000',extra)]:
  if name!='A':P=fetch(k)
  for i,z in enumerate(S):
   if name=='A':
    d,L,J=ask_A(callA(*z));assert read_A(J)==d and test(d,dot(z,z),True)
    p,b=13,30
   else:
    d,L,J=ask_B(P,callB(P,*z));assert check_packet(P,J)==d and test(d,truthB(z))
    p,b=P['p'],P['b']
   assert len({tuple(a[1:3])for a in L})==len(L)
   row0=dict(group=name,plan=k,case=i,p=p,b=b,decision=d,points=len(L),batches=L[-1][0],
    kept=len(J),explicit=len(L)*(2*p+12),sync=len(L)*12,proof=len(J)*(2*p+12))
   rows.append(row0)
   a=dict(**row0,log=L,packet=J)
   history.append(a)
   if i in (0,1,2,30,57) and (k=='A'or k=='15-10000'):pack.append(dict(plan=k,packet=J))
  cur=[v for v in rows if v['group']==name and v['plan']==k]
  print(name,k,len(S),Counter(v['decision']for v in cur),[(x,min(v[x]for v in cur),max(v[x]for v in cur),sum(v[x]for v in cur))for x in ['points','batches','kept','explicit','sync']],flush=True)
 with (D/'Cases-27.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
 save('Packets-27.json',pack)
 (D/'History-27.json.gz').write_bytes(gzip.compress(json.dumps(history,separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':run()
