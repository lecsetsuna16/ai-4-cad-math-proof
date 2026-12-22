"""Extract independent certificates for the new paths. Offline only."""
from Check21 import read,P
import json
from Emit20 import make
U=read('Public-20');L=read('Ledger-21')['jobs']
out={}
for h,plans in L.items():
 if not plans['F']['steps']:continue
 j=U['jobs'][h];g=U['geo'][j['geom']]
 for rule in 'FRQPSBC':
  p=plans[rule];st=p['steps']
  if not st or st[-1]['proof']['status']!='pass':continue
  case=[[s['a'],s['y'],s['choice']]for s in st]
  if not any(e['id']==h and [a[:2]for a in case]==[a[:2]for a in e['history']]for e in out.values()):
   out[h[:10]+'-'+rule]=make(h,j,g,case,st[-1]['proof'])
for h,p in L.items():
 if p['F']['initial']['status']=='pass':
  j=U['jobs'][h];g=U['geo'][j['geom']]
  out[h[:10]+'-Z']=make(h,j,g,[],p['B']['initial'])
(P/'Covers-21.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
for k,c in out.items():print(k,len(c['leaves']),sum(len(a)for i,p,a in c['leaves']))
for h,b in read('Explore-21')['jobs'].items():
 u=b['gate']
 if u['policy']=='F':
  j=U['jobs'][h];g=U['geo'][j['geom']]
  c=make(h,j,g,[[u['address'],u['pred'],'anchor']],u['cert'])
  (P/'Predicted-21.json').write_text(json.dumps(c,separators=(',',':'))+'\n')
