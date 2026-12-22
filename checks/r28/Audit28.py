"""Offline source checks after the packet verdict. Independent of the selector."""
from Joint28 import *
import gzip,csv
from collections import Counter
def main():
 X=load('Sources-28.json')
 logs=json.loads(gzip.decompress((D/'Log-28.json.gz').read_bytes()))
 short=[];ans=[];stats=Counter();money=Counter();mx=Counter()
 for t in logs:
  name=t['family'];p=t['packet'];z=t['decision'];log=t['log'];id=t['case']
  assert 0<len(p)<=4 and all(row in [r[1:]for r in log]for row in p)
  b=vertex_bounds(name,p)
  assert z in decisions(b),(name,id,z,b)
  if id in (0,1,7,10,14):short.append(dict(name=name,packet=p))
  x=list(map(F,X[name][id]));e=dot(target(name),x)
  assert all(abs(i)<=a for i,a in zip(x,box(name)))
  assert b[0]<=e<=b[1]
  assert len(log)==len({(i,j)for _,i,j,r in log})<=18
  for d,i,j,r in log:
   a,c=terms(name,i,j);v=a+dot(c,x)
   assert abs(v-r[0])<F(1,2) or (abs(v-r[0])==F(1,2)and not r[0]%2)
   assert r[1:]==[0,0]
  stats[name,z]+=1;money[name]+=len(log);mx[name]=max(mx[name],len(log))
  ans.append([name,id,z,len(log),log[-1][0],len(p),*b,42*len(log),12*len(log)])
 (D/'Packets-28.json').write_text(json.dumps(short,indent=1)+'\n',encoding='utf8')
 with (D/'Cases-28.csv').open('w',encoding='utf8',newline='')as fp:
  w=csv.writer(fp);w.writerow(['name','case','label','paid','rounds','kept','e_lo','e_hi','explicit','sync']);w.writerows(ans)
 print('PASS',len(logs),'packets',dict(stats),'paid',dict(money),'max',dict(mx))
if __name__=='__main__':main()
