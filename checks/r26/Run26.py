"""Offline driver. The online policy sees only a fixed chart and a call interface."""
from Policy26 import *
from Compare26 import old_policy,physical
import csv,json,gzip
def tests():
 A=[(Q(3),Q(3)),(Q(4),Q(4)),(Q(3),Q(4)),(Q(4),Q(3)),
    (Q(3)+Q(56,10**8),Q(4)-Q(56,10**8)),(Q(3)+Q(56,10**8),Q(4)-Q(26,10**8))]
 # A deliberately misapplied promise: the true value lies strictly in the gap.
 T=Scalar('promise');v=Q(25,2)+T.h/8
 y=Q(isqrt(int(v*10**30)),10**15)
 A.append((y,y))
 for i in range(21):
  x=3+Q(i,20)
  for j in [-3,-1,0,1,3]:
   s=(5+G*j)**2-x*x
   if 9<=s<=16:
    y=Q(isqrt(int(s*10**30))+int(j>0),10**15)
    if 3<=y<=4:A.append((x,y))
 return A
def oracle(T,d,x,y):
 def ask(i,j):
  u,v=T.uv(i,j,d)
  assert 0<u<1 and 0<v<1
  if T.name=='mesh':
   assert v>=u/4
   t=min(u,v)
   a=(u-t)*Q(24,25)+t*Q(12,13)
   b=(u-t)*Q(7,25)+t*Q(5,13)
   return [round(a*x-b*y),0,round(b*x+a*y)]
  return [round(u*x),0,round(u*y)]
 return ask
def ok(label,z,policy):
 if label=='pass':return z<=25
 if label=='fail':return z>25
 return policy=='review' and label=='review'and (5-G)**2<z<(5+G)**2
def main():
 X=tests();data=[];stats=[];pkts=[];advice=[]
 for k,(x,y)in enumerate(X):
  t=x*x+y*y
  for name in ('review','promise','mesh'):
   T=design(name)
   if name=='promise'and (5-G)**2<t<(5+G)**2:
    if k==6:
     bad,path=probe(T,oracle(T,30,x,y))
     assert bad=='pass' and t>25
     print('Excluded unpromised source, forced use would give',bad,len(path))
    continue
   for d in ([0,32]if name=='mesh'else [0,30,32]):
    lab,obs=probe(T,oracle(T,d,x,y))
    L={'promise':22,'mesh':25,'review':24}[name]
    assert len(obs)<=L and ok(lab,t,T.policy)
    w,pack,span=answer_box(T,d,obs,True)
    assert ok(w,t,T.policy)and len(pack)<=4
    # The box ignores some correlations. Recover a verdict from the short rows alone.
    z=answer_box(T,d,pack)[0];assert ok(z,t,T.policy)
    row=dict(name=name,bits=d,case=k,p=T.p,queries=len(obs),rounds=obs[-1][0],decision=lab,packet=len(pack),receiver=z)
    data.append(dict(**row,log=obs));stats.append(row)
    if k in (2,4,5) and d==(32 if name=='mesh'else 30):
     pkts.append(dict(name=name,bits=d,packet=[r[1:] for r in pack]))
   if name=='mesh':continue
   for method in ('two_searches','complement','fine'):
    n=1<<(14 if method!='fine'else (26 if name=='review'else 25))
    def read(i,j):
     a=lattice(legacy(Q(i,n),Q(j,n)),32)if method!='fine'else Q(i,n)
     return [round(a*x),0,round(a*y)]
    l,h=physical(name,read)if method=='fine'else old_policy(name,read,32,method=='complement')
    if not ok(l,t,name):raise ValueError((k,name,x,y,method,l))
    advice.append([name,method,k,len(h),max(t0[0]for t0 in h),l])
 for name in ['review','promise','mesh']:
  for d in sorted({r['bits']for r in stats if r['name']==name}):
   q=[r for r in stats if r['name']==name and r['bits']==d]
   print(name,d,len(q),[min(r[t]for r in q)for t in ('queries','rounds','packet')],[max(r[t]for r in q)for t in ('queries','rounds','packet')],sum(r['queries']for r in q))
 for m in ['promise','review']:
  for proto in ['two_searches','complement','fine']:
   a=[z[3]for z in advice if z[0:2]==[m,proto]]
   print(m,proto,len(a),min(a),max(a),sum(a))
 (ROOT/'Receipts-26.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
 for f,obj in [('Truth',X),('Packets',pkts)]:
  (ROOT/(f+'-26.json')).write_text(json.dumps(obj,default=str,indent=1)+'\n',encoding='utf8')
 with (ROOT/'Results-26.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.DictWriter(f,list(stats[0]));w.writeheader();w.writerows(stats)
 with (ROOT/'Baselines-26.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.writer(f);w.writerow(['policy','method','case','points','rounds','decision']);w.writerows(advice)
if __name__=='__main__':main()
