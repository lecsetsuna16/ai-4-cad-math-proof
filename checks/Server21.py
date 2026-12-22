"""Read-only original N service. One independent process. No prefetch of answers.
Without a root argument this is a sealed replay server for an identical path."""
import sys, json, hashlib
from Select20 import load,P
U=load()
if len(sys.argv)>1:
 from pathlib import Path
 root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root))
 import gzip
 from blindfield.rims import loop_channel,Service,read_case,View,digest
 meta=json.load(gzip.open(root/'results/blind20/tasks/evaluation.json.gz','rt',encoding='utf8'))
 sources={};server=None
 def activate(h,m):
  global server
  i=meta[h]['index']
  if i not in sources:sources[i]=read_case(i)[2]
  j=U['jobs'][h];geo=U['geo'][j['geom']]
  assert digest([j['G'],j['W'],geo['T']])==h
  server=Service(sources[i],View(j['G'],j['W'],loop_channel(geo['T'],tuple(geo['periodic'])),None))
 def ask(addr):return server.query(*addr)
else:
 import gzip
 R=json.load(gzip.open(P/'Ledger-21.json.gz','rt',encoding='utf8'));seq=[]
 def activate(h,m):
  global seq
  assert not seq
  seq=list(R['jobs'][h][m]['steps'])
 def ask(addr):
  r=seq.pop(0);assert r['a']==addr,'replay address changed'
  return r['y']
for line in sys.stdin:
 d=json.loads(line)
 if d[0]=='START':activate(*d[1:]);y=True
 elif d[0]=='Q':y=ask(d[1])
 else:raise ValueError('unknown operation')
 print(json.dumps(y),flush=True)
if len(sys.argv)==1:assert not seq
