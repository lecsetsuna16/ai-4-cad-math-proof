"""Diagnostic continuation. Never invoked by the seven policies.
For N15 only: one additional real request per listed prefix, billed separately.
Search without a request is also run on the 38 open B prefixes."""
from Check21 import read,emit
from Policy21 import act,State,Verify,nm,phi,response_stats
from Run21 import frozen
import sys,json,subprocess,time
from Select20 import P
def run():
 frozen();t=time.time()
 U=read('Public-20');L=read('Ledger-21')['jobs'];evidence=read('Witness-20')
 diag={h for h,b in evidence.items()if b['face']==15}
 out={}
 if len(sys.argv)>1:proc=subprocess.Popen([sys.executable,'-B','-X','utf8',str(P/'Server21.py'),sys.argv[1]],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')
 else:prev=read('Extra-21')
 def call(x):
  print(json.dumps(x),file=proc.stdin,flush=True)
  return json.loads(proc.stdout.readline())
 try:
  for h,d in L.items():
   if not d['B']['steps']or d['B']['steps'][-1]['proof']['status']!='open':continue
   j=U['jobs'][h];g=U['geo'][j['geom']];ph=phi(g,len(j['w']))
   out[h]={};bank={}
   for name in (['B','C','BC','P','R','F'] if h in diag else ['B']):
    prefix=[];s=State(j,g)
    for m in name:
     for x in d[m]['steps']:
      item=(x['ix'],x['y'])
      if item not in prefix:prefix.append(item);s.add(x['a'],x['y'])
    i,why,b=act(j,g,ph,prefix,'R',bank)
    a=g['addresses'][i];record=dict(prefix=prefix,candidates=b,i=i,address=a,choice=why)
    if h in diag:
     if len(sys.argv)>1:
      assert call(['START',h,name])
      y=call(['Q',a])
     else:
      assert prev[h][name]['address']==a
      y=prev[h][name]['received']
     s.add(a,y);later=s.verdict(True)
     record.update(received=y,result=later)
     if b.get('rays'):record['score']=response_stats(j,g,b,i,y)
     if later['status']=='open':
      v,_,f=act(j,g,ph,prefix+[(i,y)],'R',bank);record['after']=f
     print(j['t'],name,len(prefix),why,a,y,later['status'],b['status'],record.get('after',{}).get('status'),flush=True)
    out[h][name]=record
 finally:
  if len(sys.argv)>1:proc.stdin.close();assert proc.wait()==0
 if len(sys.argv)>1:emit('Extra-21',out)
 else:assert len(prev)==len(out)
 print(len(out),sum(r['B']['candidates']['status']=='opposite' for r in out.values()),'seconds',round(time.time()-t,1))
if __name__=='__main__':run()
