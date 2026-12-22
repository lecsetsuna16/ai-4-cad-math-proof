"""One exploratory rule proposed after the main seven-arm study. No recorded trajectories as input.
For a public anchor simulate its own reply to F. If this cannot already close
the whole face use S throughout. Otherwise use F throughout. No free measurements."""
from Run21 import frozen,drive
from Select20 import P,load,phi
from Policy21 import State,act,Verify,nm
import json,subprocess,time,hashlib,gzip,sys
def route(j,g,ph,bank):
 start=time.perf_counter()
 s=State(j,g)
 if s.verdict(False)['status']!='open':return {'policy':'S','why':'pre'}
 i,why,b=act(j,g,ph,[],'F',bank)
 if b is None or not b.get('rays'):return {'policy':'S','why':'no-pair'}
 v=Verify(j,g);y=list(nm(v.point(b['anchor'],i),v.M))
 s.add(g['addresses'][i],y)
 a=s.verdict(False)
 return dict(policy='F' if a['status']=='conditional-pass' else 'S',why=a['status'],
     address=g['addresses'][i],pred=y,cert=a,elapsed=time.perf_counter()-start)
def main():
 frozen()
 start=time.perf_counter()
 U=load();result={};pools={}
 cmd=[sys.executable,'-B','-X','utf8',str(P/'Server21.py'),*sys.argv[1:]]
 with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')as proc:
  def ask(a):
   print(json.dumps(a),file=proc.stdin,flush=True);return json.loads(proc.stdout.readline())
  try:
   for h,j in U['jobs'].items():
    if j['pre']!='open':continue
    g=U['geo'][j['geom']];key=j['geom']
    if key not in pools:pools[key]=phi(g,len(j['X']))
    ph=pools[key];bank={}
    gate=route(j,g,ph,bank)
    assert ask(['START',h,gate['policy']])
    run=drive(j,g,ph,gate['policy'],ask,bank,{})
    result[h]={'gate':gate,'trial':run}
    if gate['policy']=='F':print('admitted',len(result),gate['pred'],flush=True)
  finally:proc.stdin.close()
  assert proc.wait()==0
 dump={'jobs':result,'seconds':time.perf_counter()-start}
 if len(sys.argv)>1:
  (P/'Explore-21.json.gz').write_bytes(gzip.compress(json.dumps(dump,separators=(',',':')).encode(),mtime=0))
 else:
  old=json.load(gzip.open(P/'Explore-21.json.gz','rt',encoding='utf8'))
  for h,d in result.items():
   assert d['gate']['policy']==old['jobs'][h]['gate']['policy']
 print('separate exploratory replay',len(result),round(dump['seconds'],2))
if __name__=='__main__':main()
