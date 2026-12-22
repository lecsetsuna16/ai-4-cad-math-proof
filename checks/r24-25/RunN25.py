from Plan25 import *
from Lab24 import source
import time
def main():
 trajectories=[];rows=[];dur=[]
 for k,role in product(range(2),['anchor','opposite']):
  t=time.perf_counter()
  c,W,old,oracle=source(k,role)
  p={5000:106,50000:112}[c.M]
  P0,S=start(c,W,old,oracle,p)
  outcome=solve25(P0,S,p,F(1,4),'review')
  assert outcome['label']==('pass'if role=='anchor'else'fail')
  d=max(z.denominator.bit_length()-1 for _,_,x,y,_ in S.log for z in(x,y))
  B=len(S.log)
  price=sum(2*(max(x.denominator,y.denominator).bit_length()-1)for _,_,x,y,_ in S.log)
  row=dict(tau_nm=c.M,case=role,queries=B,peak_p=d,budget_p=p,rounds=max(q[1]for q in S.log),
    address_bits_fixed=2*p*B,address_bits_peak=2*d*B,variable_by_schedule_bits=price,reply_bits=84*B,label=outcome['label'])
  trajectories.append(dict(summary=row,result=outcome,log=S.log))
  rows.append(row);dur.append(round(time.perf_counter()-t,3))
  print(row, outcome.get('depths'),dur[-1],flush=True)
 table('Realised-25.csv',rows)
 (P/'TraceN-25.json.gz').write_bytes(gzip.compress(json.dumps(trajectories,default=str,separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':main()
