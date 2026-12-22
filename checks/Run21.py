"""Frozen evaluation. A synchronous server owns the source and replies once per action."""
import hashlib,subprocess,sys,json,time,os
from Select20 import load,P,phi
from Select20 import dump as _old_dump
def dump(n,x):
 import gzip
 (P/(n+"-21.json.gz")).write_bytes(gzip.compress(json.dumps(x,separators=(",",":")).encode(),mtime=0))
from Policy21 import State,act,response_stats,PLANS
def newload(n):
 import gzip
 return json.load(gzip.open(P/(n+"-21.json.gz"),'rt',encoding='utf8'))
def frozen():
 assert os.getenv('ROUND20_SINGLE')!='yes'
 for line in (P/'Frozen-21.txt').read_text().splitlines():
  sha,f=line.split('  ')
  assert hashlib.sha256((P/f).read_bytes()).hexdigest()==sha,f
def drive(j,g,ph,method,call,bank,cache):
 old=method in 'BC'
 r=State(j,g,old)
 # Coefficient data here are deterministic functions of the visible frame only.
 r.proof.engine.data=cache.setdefault('coefficients',{})
 reports=[];start=time.perf_counter()
 def decide():
  key=(old,str(r.hist))
  if key not in cache:
   t=time.perf_counter();a=r.verdict(True)
   cache[key]=(a,time.perf_counter()-t)
  return cache[key]
 v,dt=decide();init=v;prev=dt
 out={'initial':v,'initial_sec':dt,'steps':reports}
 for step in range(4):
  if v['status']!='open':break
  t=time.perf_counter()
  i,rule,b=act(j,g,ph,r.hist,method,bank)
  a=g['addresses'][i];assert all(k!=i for k,_ in r.hist)
  u={'ix':i,'a':a,'choice':rule}
  if b is not None:
   u['search']=b['ref']=b.get('ref',len(bank)-2)
   u['search_status']=b['status']
  u['plan_sec']=time.perf_counter()-t
  seek=time.perf_counter();y=call(['Q',a]);u['ask_sec']=time.perf_counter()-seek
  assert len(y)==3 and all(type(z)==int for z in y)
  if b and b.get('rays'):u['probe']=response_stats(j,g,b,i,y)
  u['y']=y
  t=time.perf_counter();r.add(a,y);u['update_sec']=time.perf_counter()-t
  v,d=decide();u['proof_sec']=d
  assert v['status'] in ('pass','open','fail')
  u['proof']=v;reports.append(u)
 out['elapsed']=time.perf_counter()-start
 return out
def main():
 frozen();start=time.perf_counter()
 U=load();jobs={};pool={};books={};anchors=0
 cmd=[sys.executable,'-B','-X','utf8',str(P/'Server21.py'),*sys.argv[1:]]
 with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')as proc:
  def call(x):
   print(json.dumps(x),file=proc.stdin,flush=True)
   line=proc.stdout.readline();assert line
   return json.loads(line)
  try:
   for h,j in U['jobs'].items():
    if j['pre']!='open':continue
    g=U['geo'][j['geom']]
    if j['geom']not in pool:pool[j['geom']]=phi(g,len(j['w']))
    trials={};bank={};cache={}
    for method in PLANS:
     assert call(['START',h,method])
     trials[method]=drive(j,g,pool[j['geom']],method,call,bank,cache)
    jobs[h]=trials
    books[h]=[dict(**v,prefix=json.loads(k.replace('(','[').replace(')',']')))for k,v in bank.items()if k!='_ver']
    assert [r['ref']for r in books[h]]==list(range(len(books[h])))
    anchors+=sum('anchor'in r for r in books[h])
    if len(jobs)%5==0:print('frames',len(jobs),'anchors',anchors,'s',round(time.perf_counter()-start,2),flush=True)
  finally:proc.stdin.close()
  assert proc.wait()==0
 t=time.perf_counter()-start;assert len(jobs)==60
 if len(sys.argv)>1:
  dump('Ledger',dict(seconds=t,jobs=jobs));dump('Evidence',books)
 else:
  def remove_times(x):
   if isinstance(x,dict):return {k:remove_times(v)for k,v in x.items() if k not in ['elapsed','sec']and not k.endswith('_sec')}
   if isinstance(x,(tuple,list)):return list(map(remove_times,x))
   return x
  assert remove_times(jobs)==remove_times(newload('Ledger')['jobs'])
  assert remove_times(books)==remove_times(newload('Evidence'))
 print('PASS 60 x 7 real or sealed loops',round(t,3))
if __name__=='__main__':main()
