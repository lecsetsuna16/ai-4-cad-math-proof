"""Post-run attribution, never read by a receiver."""
from Select20 import *
import csv
from collections import Counter
G=load('Log');D=load('Obstacles');I=load('Invoice');S=load('Receipts')
rows=[];counts=Counter()
for h,x in G.items():
 if x['pre']!='open':continue
 a=I['jobs'][h];t=D.get(h,{})
 row=dict(id=h,name=a['face'],actual=a['truth'],plain96=x['old96']['ok'])
 for r,k in [('A','B'),('C','C')]:
  p=x[r];z=p[-1]
  if z['status']=='pass':result='static' if len(p)==1 else 'history'
  elif z['status']=='fail':result='direct'
  elif r in t or 'AC' in t:result='opposite'
  else:result='undetermined'
  b=t.get(r,t.get('AC',{}))
  row.update({k:result,k+'n':len(p)-1,k+'where':str(z.get('block',[])),k+'contrast_nm':str(b.get('over_nm',[])),k+'address':str(b.get('uv',[]))})
  counts[k,result]+=1
 rows.append(row)
print(counts)
with (P/'Reasons-20.csv').open('w',newline='',encoding='utf-8-sig')as f:
 o=csv.DictWriter(f,list(rows[0]));o.writeheader();o.writerows(rows)
