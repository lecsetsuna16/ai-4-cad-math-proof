"""Extract only the final certified leaves. Proposals are untrusted by Audit20."""
from Select20 import *
from Receiver20 import Receiver
from Gate20 import halve
def make(h,j,G,case,frame):
 resp=Receiver(j,G)
 a=frame['cover']
 e=resp.engine
 if case:
  for addr,y,_ in case:resp.feed(addr,y)
 assert e.state()==e.orig
 v=resp.verdict(True);assert v['status']=='pass'
 assert a==v['cover']
 out=[]
 for c,path in a:
  m,n,L=e.make(c)
  for k,d in enumerate(path):L=halve(m,n,L,k%2)[int(d)]
  actions=[]
  for t,f in enumerate(L):
   i=len(e.trace);assert e.comp(f)
   if i==len(e.trace):continue
   r=e.trace[-1]
   if r[0]=='pair':actions.append([t,r[1]])
   else:actions.append([t,[[r[0],r[1]*4096]]])
  out.append([resp.keep[c],path,actions])
 return dict(id=h,history=case,leaves=out)
if __name__=='__main__':
 U=load();R=load('Receipts');L=load('Log');out=[]
 for h,f in L.items():
  if f['pre']!='open':continue
  j=U['jobs'][h];g=U['geo'][j['geom']]
  if f['initial']['status']=='pass':out.append(make(h,j,g,[],f['initial']))
  else:
   for policy in ('A','C'):
    if f[policy][-1]['status']=='pass':out.append(make(h,j,g,R[h][policy]['path'][:len(f[policy])-1],f[policy][-1]))
 print([(len(e['history']),len(e['leaves']),sum(len(a)for c,p,a in e['leaves']))for e in out])
 (P/'Certificate-20.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf8')
