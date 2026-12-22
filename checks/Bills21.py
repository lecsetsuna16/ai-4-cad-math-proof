"""Offline-only join of frozen receipts, costs and grades. Counts one full reply per address."""
from pathlib import Path
from collections import Counter
import csv,json,gzip
P=Path(__file__).resolve().parent
def read(f):return json.load(gzip.open(P/(f+'.json.gz'),'rt',encoding='utf8'))
def fee(a):return 3+len(a)+sum(len(str(abs(x)))for x in a)
def dump(name,rows):
 with (P/name).open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def bill():
 J=read('Public-20')['jobs'];I=read('Invoice-20')
 ledger=read('Ledger-21');D=ledger['jobs'];V=read('Evidence-21')
 assert len(J)==120 and len(D)==60 and I['common']==1067447 and I['header']==392
 base=list(csv.DictReader((P/'Jobs-20.csv').open(encoding='utf-8-sig')))
 baseline={(r['id'],int(r['budget']),r['plan']):r for r in base}
 jobs=[];summary=[];steps=[]
 for plan in 'BCSQPRF':
  for n in (0,1,2,4):
   s=Counter()
   for h,j in J.items():
    a=I['jobs'][h];bad=a['truth']=='有效域超限'
    status='pass';k=cost=0;reason=j['pre'];proof=choose=0.
    if h in D:
     r=D[h][plan];c=r['initial'];proof+=r['initial_sec']
     if c['status']=='pass':reason='static96'
     for st in r['steps'][:n]:
      k+=1;c=st['proof'];cost+=fee(st['a'])+fee(st['y'])
      proof+=st['proof_sec']+st['update_sec'];choose+=st['plan_sec']
      reason=c.get('reason',c['status'])
      if 'search'in st:
       ref=V[h][st['search']];s['search']+=1;s['search_sec']+=ref['sec']
       if 'rays'in ref and ref['rays']:
        m=st['probe'];s['pairs']+=m['pairs'];s['split']+=m['split'];s['cert_queries']+=1
        s['rays_disjoint']+=m['matched'];s['cleared']+=m['clear'];s['ray_box_keep']+=m['buckets']
        s['all_tied']+=int(ref['rank']['maxSame']==ref['rank']['minSame'])
        s['first_both']+=int(k==1)
       elif ref['status']=='anchor-open':s['anchor_open']+=1
       else:s['search_open']+=1
      if n==4:
       steps.append(dict(job=h,face=a['face'],t=j['t'],b=j['b'],D=j['D'],plan=plan,k=k,u=st['a'][0],v=st['a'][1],
        response_nm=str(st['y']),rule=st['choice'],bank=st.get('search',''),search=st.get('search_status',''),
        pairs=st.get('probe',{}).get('pairs',''),split=st.get('probe',{}).get('split',''),
        clear=st.get('probe',{}).get('clear',''),tail=st.get('probe',{}).get('taildirect',''),after=c['status']))
     status=c['status']
    if status=='fail' and not bad or status=='pass' and bad:raise ValueError((h,n,plan))
    fallback=(a['fallback']if n else a['push'])if status=='open' else 0
    if plan in 'BC':
     row=baseline[h,n,plan]
     assert status==row['status']and int(row['reads'])==k and int(row['QE'])==cost and int(row['full'])==fallback
    s[status]+=1;s['read']+=k;s['goodRead']+=k*(not bad);s['wire']+=cost;s['net']+=fallback
    s['calc']+=proof;s['selection']+=choose
    if status=='open':s['openBad']+=int(bad)
    jobs.append(dict(job=h,face=a['face'],t=j['t'],b=j['b'],D=j['D'],pre=j['pre'],plan=plan,budget=n,
        k=k,status=status,why=reason,wire=cost,network=fallback,truth=a['truth'],compute_s=round(proof,6),selection_s=round(choose,6)))
   total=s['wire']+s['net']+I['header']
   summary.append(dict(plan=plan,budget=n,reads=s['read'],good_reads=s['goodRead'],passes=s['pass'],reject=s['fail'],
    fallback=s['open'],unhit=s['openBad'],wire=s['wire'],full=s['net'],header=I['header'],common=I['common'],
    extra=total,total=total+I['common'],proof_s=round(s['calc'],3),selection_s=round(s['selection'],3),
    searches=s['search'],search_s_cold=round(s['search_sec'],3),with_rays=s['cert_queries'],anchor_open=s['anchor_open'],
    search_open=s['search_open'],tie_all=s['all_tied'],opposites=s['pairs'],split=s['split'],split_segments=s['rays_disjoint'],
    anchored_directions=s['cleared'],possible_tail_after=s['ray_box_keep']))
 dump('Bills-21.csv',summary);dump('Steps-21.csv',steps);dump('Jobs-21.csv',jobs)
 for v in summary:
  if v['budget']==4:print(*(v[k]for k in ['plan','reads','passes','reject','fallback','extra','with_rays','opposites','split','anchored_directions','tie_all']))
 print('Wall time',round(ledger['seconds'],2))
if __name__=='__main__':bill()
