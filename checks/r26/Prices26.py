"""Explicit-address and synchronised protocols. Per-run common initial fields excluded.
Rational squared inputs at the examples below need no floating square roots."""
from Policy26 import *
import json,csv
from itertools import combinations
def emit(z):
 n=isqrt(z.numerator//z.denominator)
 return n+int(4*z>(2*n+1)**2 or 4*z==(2*n+1)**2 and n%2!=0)
def proof(mode):
 T=design(mode)
 squares=(Q(10),Q(15)if mode=='review'else Q(15)-20*G)
 def read(i,j):
  U=T.uv(i,j,30)[0];a,b=[emit(z*U**2) for z in squares]
  return [a,0,b]
 dec,log=probe(T,read)
 w,short,_=answer_box(T,30,log,True)
 assert w==dec==('review'if mode=='review'else'pass')
 n=4 if mode=='review'else 2
 assert len(short)==n
 # Independent support condition for all subsets one smaller than our witness.
 # Starting at the actual source, single-coordinate movements create competing
 # decision obligations in each of these directions. For the review example
 # also use openness at the centre (no rational U causes a half tie).
 support=[]
 for i,(_,a,b,ans)in enumerate(log):
  U=T.uv(a,b,30)[0]
  tags=[]
  for ax,z in enumerate(squares):
   for h in ([1,-1]if mode=='review'else[1]):
    e=20*G if mode=='review'else 40*G
    y=z+h*e;assert 9<y<16
    if emit(y*U**2)!=ans[2*ax]:tags.append((ax,h))
   assert 4*z*U*U!=(2*ans[2*ax]-1)**2 and 4*z*U*U!=(2*ans[2*ax]+1)**2
  assert len(tags)<=1
  support.append(tags)
 assert len({tag for tags in support for tag in tags})==n
 return dict(contract=mode,squares=squares,query_count=len(log),decision=w,min_receipts=n,packet=[r[1:]for r in short],log=log,necessary_groups=support)
def run():
 cases=[proof(m)for m in ['promise','review']]
 (ROOT/'ProofCost-26.json').write_text(json.dumps(cases,indent=1,default=str)+'\n',encoding='utf8')
 print('minimum retained receipts',[(a['contract'],a['query_count'],a['min_receipts'])for a in cases])
 raw={net['contract']:len(net['controls'])*4*net['width']for net in json.loads((ROOT/'Nets-26.json').read_text())}
 cold=8*sum(len((ROOT/(n+'26.py')).read_bytes().replace(b'\r\n',b'\n')) for n in ['Maps','Policy'])
 data=[]
 for mode in ('review','promise'):
  for c,pts,bits,rounds in [('old48',48,14,24),('old26',26,14,25),('candidate',48 if mode=='review'else 44,12 if mode=='review'else 11,24 if mode=='review'else 22),('active',24 if mode=='review'else 22,12 if mode=='review'else 11,23 if mode=='review'else 22)]:
   data.append([mode,c,bits,pts,rounds,2*bits*pts,12*pts,(12+2*bits)*pts])
 data.append(['mesh','active',12,25,24,600,300,900])
 with (ROOT/'Costs-26.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.writer(f);w.writerow(['mode','method','p','points','rounds','address','sync','explicit']);w.writerows(data)
 costs=[]
 for m in ['promise','review']:
  active=next(q for q in data if q[:2]==[m,'active'])
  for ref in ['old48','old26']:
   baseline=next(q for q in data if q[:2]==[m,ref])
   for proto,idx in [('explicit',7),('sync',6)]:
    delta=baseline[idx]-active[idx]
    for title,extra in [('catalogue',8),('recipe',256),('raw_net',raw[m]+256),('source_code',cold+256)]:
     costs.append([m,ref,proto,delta,title,extra,delta-extra,100*delta-extra,extra//delta+1])
 with (ROOT/'Amortise-26.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.writer(f);w.writerow(['mode','base','protocol','gross_ceiling_gap','header','once','one_net_gap','hundred_net_gap','first_strict']);w.writerows(costs)
 print('fixed recipe 256 bits, raw templates',raw,'source_code bits before recipe',cold)
if __name__=='__main__':run()
