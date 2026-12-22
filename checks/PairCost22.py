"""Pair-only prices. One surcharge for opening an unseen address or a weight.
Original nm triple cost 9, carried in abstract service units. No inference on live sources."""
import csv,json
from pathlib import Path
P=Path(__file__).parent
def main():
 cases=json.loads((P/'Regression-22.json').read_text(encoding='utf8'))
 rows=list(csv.DictReader((P/'Channels-22.csv').open(encoding='utf-8-sig')))
 costs=[]
 for t,c in cases.items():
  def best(h):
   return min((int(r['nested']),int(r['u']),int(r['v']),r['axis'])for r in rows if r['tau_um']==t and r['in_H']==h)
  for key,h in [('nested-old','1'),('nested-other','0')]:
   k,x,y,a=best(h)
   costs.append([t,key,str((x,y)),a,k,3*k,int(h=='0'),0,3*k+9*int(h=='0')])
  k,i=min((k,int(i))for i,k in c['weight_slots'].items())
  costs.append([t,'weight',str(i),'w',k,k,0,1,5+k])
  costs.extend([[t,key,'-','-',None,None,None,None,'inf']for key in ['all-1nm','xyz-only']])
 with (P/'PairCost-22.csv').open('w',newline='',encoding='utf-8-sig')as f:
  w=csv.writer(f);w.writerow(['tau_um','menu','address_or_pole','first_axis','depth','payload_prefix_bits','new_triples','weight_opens','price'])
  w.writerows(costs)
 print('PASS',len(costs),'pair-only costs')
if __name__=='__main__':main()
