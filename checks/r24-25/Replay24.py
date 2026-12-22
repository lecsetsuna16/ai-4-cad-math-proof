"""Offline driver only. Policy has access to Frame, W, old positions and oracle(q).
Read all four histories as separate runs. No advice from the alternative source."""
from Lab24 import source
from Locate24 import *
import sys,time
def compress(name,data):
 (P/name).write_bytes(gzip.compress(json.dumps(data,separators=(',',':'),default=str).encode(),mtime=0))
def main(which):
 records=[];stats=[];times=[]
 local=which=='local'
 if local:from Local24 import make,play
 for k in [0,1]:
  for role in ('anchor','opposite'):
   t0=time.perf_counter()
   c,W,h,ans=source(k,role);M=c.M
   depth=16 if local else int(which)
   B,S=start(c,W,h,ans,depth)
   t1=time.perf_counter();gamma=F(1,4)if depth<=88 else F(1,10**7)
   if local:
    tree,data=make(B,[2750000,6800000,2750000],48)
    if 'open' in tree:
     result=dict(label='tree-open');budget=rounds=None;stat={}
    else:
     iv,rounds=play(tree,S)
     result=local_result(B,iv,gamma,'review')
     budget=14+sum(r[2]for r in data)
     def allq(x):
      if not x:return set()
      return {tuple(x[:2])}|allq(x[5])|allq(x[6])
     fixed=len(set().union(*(allq(x)for x in tree))|{(int(x*N),int(y*N))for x,y in anchor})
     stat=dict(details=data,tree=tree,posterior=iv,static=fixed,conditional_rounds=max(r[2]for r in data)+1)
   else:
    plans=locate(B,S,depth);rounds=max(row[1]for row in S.log)
    result=estimate_all(B,plans,gamma,'review');stat=dict(brackets=plans)
    budget=14+42*depth
   t2=time.perf_counter()
   q=len(S.log);summary=dict(M=M,source=role,depth=depth,gamma=gamma,contract='review',queries=q,
    all_address_bits=q*depth*2,all_reply_bits=q*84,rounds=rounds,ceiling_asked=budget,
    static_after_pilot=stat.get('static'),radius_nm=float(F(result['radius_nm']))if 'radius_nm'in result else None,label=result['label'])
   print(summary,'seconds',round(t2-t0,3),flush=True)
   records.append(dict(summary=summary,proof=stat,result=result,log=S.log))
   stats.append(summary);times.append([round(t1-t0,4),round(t2-t1,4)])
 compress('Trace'+which+'-24.json.gz',records);table('Run'+which+'-24.csv',stats)
 print('Seconds prelude/selection+source+cert',times)
if __name__=='__main__':main(sys.argv[1])
