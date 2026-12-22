"""Separate evaluator for N series only. All inputs to Select are public or already reported.
No private data or other panels. No changes to the source tree. Optional regression after freeze."""
import sys,time,csv,hashlib
from pathlib import Path
from collections import Counter
from Select20 import *
from Blind20 import Blind
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from blindfield.rims import loop_channel,Service,read_case,View,digest
from weightaudit.delivery import Price
from weightaudit.review_math import pieces
from blindfield.check import record
from weightaudit.review import BASE,load_input
def inp(n):return json.load(gzip.open(root/'results/blind20'/(n+'.json.gz'),'rt',encoding='utf8'))
def fee(s):
 return len(s)+2+sum(len(str(abs(q))) for q in s[1:])
def evaluation():
 t0=time.perf_counter();U=load();R={};ops=Counter()
 T=inp('tasks/evaluation')
 # Index for routing requests to the physically correct source. Never supplied to Select.
 for i in range(20):
  ids=[h for h,r in T.items()if r['index']==i and U['jobs'][h]['pre']=='open']
  if not ids:continue
  _,_,source=read_case(i)
  geo=U['geo'][U['jobs'][ids[0]]['geom']]
  mask=loop_channel(geo['T'],tuple(geo['periodic']))
  ph=phi(geo,len(U['jobs'][ids[0]]['X']))
  for h in ids:
   j=U['jobs'][h]
   assert geo==U['geo'][j['geom']]
   env=Service(source,View(j['G'],j['W'],mask,None))
   assert h==digest([j['G'],j['W'],geo['T']])
   trials={}
   for rule in ('A','C'):
    t=time.perf_counter();s=(Blind if rule=='C' else Select)(j,geo,ph);path=[];elapsed=0.
    for k in range(4):
     index,reason=s.pick(rule);a=s.addr[index]
     begin=time.perf_counter();reply=env.query(*a);elapsed+=time.perf_counter()-begin
     path.append([a,reply,reason])
     if over(reply,j['t']):break
     s.add(index,reply)
    trials[rule]=dict(path=path,compute=time.perf_counter()-t-elapsed,measuring=elapsed)
   # Exploratory fifth address AFTER the original 4; not charged to 4-question experiments.
   if len(trials['A']['path'])==4 and not over(trials['A']['path'][-1][1],j['t']) and not j['D']:
    o=Select(j,geo,ph)
    for a,y,_ in trials['A']['path']:o.add(o.addr.index(a),y)
    k,why=o.pick('C')
    a=o.addr[k]
    trials['extra']=[a,env.query(*a),why]
   R[h]=trials
  print('routed',i+1,len(ids),round(time.perf_counter()-t0,2),flush=True)
 dump('Receipts',R)
 # Only now compare prior trace, accounting, truth and charge ledger.
 cost=inp('costs/charges')
 prices=Price(None,root/'results/blind20/costs/ledger.json')
 J={x['task']:x for x in cost['jobs']}
 truth={r['题面散列']:r['实际状态']for r in csv.DictReader((root/'results/blind20/tables/验收真值.csv').open(encoding='utf-8-sig'))}
 a={'common':sum(j['initial'][k]['qwen'] for j in J.values()for k in ['D','T']),'header':cost['headers']['D']['qwen'],'jobs':{}}
 for i in range(20):
  old={r['task']:r['paths']['tied_predict']['reads']for r in inp('rims/%02d'%i)['records']['cubic']['rows']}
  for h,path in old.items():
   for addr,y in path:
    for pay in [['Q',*addr],['E',*y]]:
     f=prices(pay)['qwen']
     ops['old-fee-checked']+=1
     assert f==fee(pay),(pay,f,fee(pay))
   if h in R:
    pth=[r[:2] for r in R[h]['A']['path']]
    if pth!=path[:4]:
     print('trace discrepancy',i+1,h[:8],path[:4],pth);ops['mismatch']+=1
    for addr,y,_ in R[h]['C']['path']:
     for pay in [['Q',*addr],['E',*y]]:
      try:assert fee(pay)==prices(pay)['qwen'];ops['new-ledger']+=1
      except Exception:ops['new-estimate']+=1
   row=J[h]
   a['jobs'][h]=dict(face='N%02d'%(i+1),truth=truth[h],push=cost['source'][str(i)]['push']['qwen'],
      fallback=cost['source'][str(i)]['fallback']['qwen'],original=path[:4],
      costs={str(cap):row['paths']['cubic/tied_predict']['costs'][str(cap)]['full']['qwen'] for cap in (0,1,2,4)})
 print('SUMMARY',len(R),a['header'],a['common'],dict(ops))
 a['ledger']=dict(ops)
 dump('Invoice',a)
if __name__=='__main__':evaluation()
