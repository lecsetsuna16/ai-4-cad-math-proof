"""Post-run comparisons; no proposals are made with these data."""
from Bills21 import *
from Check21 import check_files
import hashlib
from pathlib import Path
def main():
 check_files()
 sha,f=(P/'ExploreFreeze-21.txt').read_text().strip().split('  ');assert hashlib.sha256((P/f).read_bytes()).hexdigest()==sha
 U=read('Public-20');L=read('Ledger-21')['jobs'];X=read('Extra-21');E=read('Evidence-21')
 inv=read('Invoice-20');I=inv['jobs'];gate=read('Explore-21')
 known=read('Obstacles-20');k={h for h in known if known[h]}
 judgements=[];stats=Counter()
 for h,s in X.items():
  j=U['jobs'][h];a=I[h];result=s['B']['candidates']
  rays=result.get('rays',[])
  if rays:stats['known']+=int(h in k);stats['amount']+=a['fallback']
  judgements.append(dict(id=h,face=a['face'],t=j['t'],b=j['b'],D=j['D'],truth=a['truth'],price=a['fallback'],
   before=int(h in k),now=result['status'],rays=len(rays),weights=sum(x['kind']=='weights' for x in rays),
   absent=sum(x['kind']=='absent' for x in rays),mixed=sum(x['kind']=='mixed'for x in rays),next=str(s['B']['address'])))
 print('blind 4-question B diagnostic',stats,'old-only comparison cost',sum(I[h]['fallback']for h in k))
 dump('Status-21.csv',judgements)
 new=[];work=[]
 for n in (0,1,2,4):
  tokens=0;counts=Counter()
  for h,data in gate['jobs'].items():
   u=data['gate'];r=data['trial'];old=L[h][u['policy']]
   assert u['policy'] in ('F','S')
   if u['policy']=='F':
    assert u['why']=='conditional-pass'and u['address']==old['steps'][0]['a']
    assert E[h][old['steps'][0]['search']]['prefix']==[]
   assert [(v['a'],v['y'])for v in old['steps']]==[(v['a'],v['y'])for v in r['steps']]
   a=I[h];z=r['steps'][:n];v=z[-1]['proof']if z else r['initial']
   b=v['status'];assert b in ('pass','open','fail')
   assert b=='open'or (b=='fail')==(a['truth']=='有效域超限')
   shown=sum(fee(q['a'])+fee(q['y'])for q in z)
   net=(a['push'if not n else 'fallback'])if b=='open'else 0
   counts['wire']+=shown;counts['full']+=net;counts['reads']+=len(z);counts[b]+=1
   work.append(dict(id=h,face=a['face'],t=U['jobs'][h]['t'],b=U['jobs'][h]['b'],why=u['why'],branch=u['policy'],budget=n,
    used=len(z),wire=shown,full=net,outcome=b))
  price=counts['wire']+counts['full']+inv['header']
  new.append(dict(budget=n,reads=counts['reads'],passes=60+counts['pass'],fail=counts['fail'],fallback=counts['open'],
       wire=counts['wire'],full=counts['full'],extra=price,total=price+inv['common']))
 dump('Exploratory-21.csv',new);dump('Route-21.csv',work)
 print('exploratory',new[-1])
 info=[];fee5=0
 for h,b in X.items():
  for title,r in b.items():
   if 'received'not in r:continue
   fee5+=fee(r['address'])+fee(r['received'])
   info.append(dict(t=U['jobs'][h]['t'],start=title,length=len(r['prefix']),rule=r['choice'],new=str(r['address']),
        reply=str(r['received']),earlier_pairs=len(r['candidates'].get('rays',[])),split=r.get('score',{}).get('split',0),
        clear=r.get('score',{}).get('clear',0),status=r['result']['status'],new_pairs=len(r['after'].get('rays',[]))))
 print('extra N15 calls nominal price',len(info),fee5)
 dump('Supplement-21.csv',info)
if __name__=='__main__':main()
