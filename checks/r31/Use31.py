"""Offline plan preparation and minimal receiver. No source parameters, filenames, or truth in a deployment object."""
import json,sys
from Robust31 import load,solve,initial,dump
from Atlas31 import decode,render_eval,header,build
def produce():
 models=json.loads(open('Dev31.json',encoding='utf8').read())
 packet=[]
 for i in [0,1,14,15]:
  z=load('Dev31.json')[i]
  r=solve(z)
  record={'input':models[i],'initial':r['initial']}
  if r['initial']=='both':
   candidates=build(z,r)
   assert candidates
   record.update(header=header(candidates[0]))
  packet.append(record)
 dump('Deploy31.json',packet)
def receiver(packet,answers):
 # Only authenticated, same-source replies to a certified header are in scope.
 if packet['initial']!='both':
  if answers:raise ValueError('not queried')
  return {'verdict':packet['initial']}
 p=decode(packet['header']);J=p['J']
 if not answers:return dict(next='J',xy=J['xy'],left_bits=J['p'])
 if answers[0]not in [0,1]:raise ValueError('need trusted true membership; unknown is not 0')
 index=str(int(answers[0]!=J['centered_code']))
 keys=[k for k in sorted(p['ask'])if k.startswith(index)]
 if len(answers)>1+len(keys):raise ValueError('extra replies')
 if len(answers)<=len(keys):
  remaining=[]
  for k in keys[len(answers)-1:]:
   a=p['ask'][k]
   remaining.append(dict(panel=a['side'],local=a['dial'],physical=render_eval(p,a['side'],a['dial'])))
  return dict(next='Z',local_bits=p['p'],physical_bits=p['b'],in_order=remaining)
 r={k:n<=p['ask'][k]['cut']for n,k in zip(answers[1:],keys)}
 if p['n']==2:return dict(verdict='pass'if r[index+'hard']else'reject')
 lo,hi=r[index+'lo'],r[index+'hi']
 if lo and not hi:return dict(verdict='conflict')
 return dict(verdict='pass'if lo else'reject'if not hi else'review')
if __name__=='__main__':
 if sys.argv[1:] == ['--prepare']:produce()
 else:
  packets=json.loads(open('Deploy31.json',encoding='utf8').read())
  print(json.dumps(receiver(packets[int(sys.argv[1])],list(map(int,sys.argv[2:]))),default=str))
