"""Offline scorekeeper. Only the precommitted D, geometry and transcript prefix
are given to Receiver. Truth joins only AFTER geometry decisions."""
import sys,time,json,csv
from Select20 import load,dump,over,phi,Select
from Receiver20 import Receiver
from Gate20 import Gate
from Blind20 import Blind
from pathlib import Path
from collections import Counter
HOME=Path(__file__).parent
def price(n):return 3+len(n)+sum(len(str(abs(x)))for x in n)
def paths():
 start=time.perf_counter()
 U=load();R=load('Receipts');F={};ph={}
 for h,j in U['jobs'].items():
  F[h]={'pre':j['pre']}
  if j['pre']!='open':continue
  t=time.perf_counter();g=U['geo'][j['geom']]
  if j['geom']not in ph:ph[j['geom']]=phi(g,len(j['X']))
  x=Receiver(j,g)
  base=Gate(j,g).prove(96)
  c0=x.verdict(True)
  u=dict(old96=base,initial=c0,zeroTime=time.perf_counter()-t)
  for rule in ('A','C'):
   p=(Select if rule=='A' else Blind)(j,g,ph[j['geom']])
   v=Receiver(j,g);v.engine.data=x.engine.data
   u[rule]=[c0]
   # Don't decide from or re-use a different path. Stop at the first verified answer.
   for a,y,act in R[h][rule]['path']:
    if u[rule][-1]['status']!='open':break
    i,r=p.pick(rule)
    assert a==p.addr[i]and r==act
    tic=time.perf_counter();v.feed(a,y)
    status=v.verdict(True)
    status['sec']=time.perf_counter()-tic;u[rule].append(status)
    p.add(i,y)
  F[h].update(u)
 print('Proof engine seconds including regenerated choices',round(time.perf_counter()-start,3))
 dump('Log',F)
 return F
def invoice(F):
 U=load();R=load('Receipts');I=load('Invoice')
 data=[];sums=[]
 for n in [0,1,2,4]:
  for plan in ['A','Z','B','C']:
   s=Counter(header=I['header'],common=I['common'])
   for h,j in U['jobs'].items():
    p=F[h];a=I['jobs'][h];bad=a['truth']=='有效域超限'
    s['bad' if bad else 'good']+=1
    k=0;Q=0;t=0.;reason=p['pre']
    if reason!='open':decision='pass'
    else:
     tr='C'if plan=='C' else 'A'
     decision='open'
     if plan!='A':
      decision=p['initial']['status'];t+=p['zeroTime']
      if decision=='pass':reason='new-static'
     if decision=='open':
      for addr,y,mode in R[h][tr]['path'][:n]:
       k+=1;Q+=price(addr)+price(y)
       if over(y,j['t']):decision='fail';reason='reading';break
       if plan in ('B','C'):
        step=p[tr][k];t+=step['sec'];decision=step['status']
        if decision=='pass':reason='conditional';break
        assert decision=='open'
     if decision=='open':reason='no-certificate'
    net=(a['fallback']if n else a['push'])if decision=='open' else 0
    if plan=='A'and p['pre']=='open':
     assert Q+net==a['costs'][str(n)]
     assert [v[:2]for v in R[h]['A']['path']]==a['original']
    assert not (bad and decision=='pass')and not (not bad and decision=='fail')
    s[decision]+=1;s[reason+'-jobs']+=1;s['queries']+=k;s['goodQueries']+=k*(not bad)
    s['frames']+=Q;s['nets']+=net;s['offlineSec']+=t
    data.append(dict(id=h,face=a['face'],tau=j['t'],b=j['b'],D=j['D'],pre=p['pre'],budget=n,plan=plan,
       status=decision,why=reason,reads=k,QE=Q,full=net,truth=a['truth'],proofSec=round(t,6)))
   s['increment']=s['header']+s['frames']+s['nets'];s['total']=s['increment']+s['common']
   s['offlineSec']=round(s['offlineSec'],4)
   sums.append(dict(budget=n,plan=plan,**s))
   print(n,plan,*(s[t]for t in ('queries','goodQueries','pass','fail','open','frames','nets','increment','offlineSec')))
 assert len(data)==1920
 (HOME/'Cost-20.json').write_text(json.dumps(sums,indent=2)+'\n',encoding='utf8')
 with (HOME/'Jobs-20.csv').open('w',encoding='utf-8-sig',newline='')as f:
  o=csv.DictWriter(f,list(data[0]));o.writeheader();o.writerows(data)
if __name__=='__main__':invoice(load('Log')if '--bill-only'in sys.argv else paths())
