"""Online proof engine: independent of hidden job names, reference truth and receipts."""
from Joint20 import Joint
from Transfer20 import Transfer
import os
from Select20 import F,over
def crop(g):
 # A positive homogeneous control hull contains each trim arc and its connectors.
 # Leave ALL charts of a periodic parameterization. No seam is silently excised.
 T=g['T']
 if any(g['periodic']):return list(range(len(g['charts'])))
 a=[p for ring in T[4]for arc in ring for p in arc]
 if not a or any(len(p)!=3 or p[2]<=0 for p in a):return list(range(len(g['charts'])))
 eps=F(T[1])
 lo=[min(F(t[i],t[2])for t in a)-eps for i in [0,1]]
 hi=[max(F(t[i],t[2])for t in a)+eps for i in [0,1]]
 def keep(r):
  x,y,z,w=map(F,r)
  return not(y<lo[0] or hi[0]<x or w<lo[1] or hi[1]<z)
 return [k for k,(r,_)in enumerate(g['charts'])if keep(r)]
class Receiver:
 def __init__(self,j,g,domain=True):
  self.keep=crop(g)if domain else list(range(len(g['charts'])))
  self.engine=(Transfer if os.environ.get('ROUND20_SINGLE')=='yes' else Joint)(j,{**g,'charts':[g['charts'][k]for k in self.keep]})
  self.g=g;self.j=j;self.replies=[];self.bad=False;self.conflict=False
 def feed(self,a,y):
  assert type(a)==list and a in self.g['addresses']and all(type(z)==int for z in a)
  if any(aa==a and yy!=y for aa,yy in self.replies):self.conflict=True
  self.replies.append((a,y))
  if not self.engine.add(a,y):self.conflict=True
  if over(y,self.j['t']):self.bad=True
 def verdict(self,attested=False,cap=96):
  if self.conflict or not self.keep:return dict(status='conflict' if self.conflict else 'check-domain')
  if self.bad:return dict(status='fail' if attested else 'conditional-fail')
  cert=self.engine.prove(cap)
  if cert['ok']:status='pass' if attested else 'conditional-pass'
  else:status='open'
  return dict(status=status,keep=self.keep,**cert)
if __name__=='__main__':
 import sys,json
 from Select20 import load,phi
 from Blind20 import Blind
 U=load();j=U['jobs'][sys.argv[1]];g=U['geo'][j['geom']]
 if j['pre']!='open':print('inherited prefilter (no new queries)',j['pre']);sys.exit()
 r=Receiver(j,g)
 p=Blind(j,g,phi(g,len(j['X'])))
 for arg in sys.argv[2:]:
  a,q=json.loads(arg)
  if a not in p.addr or len(q)!=3 or any(type(z)!=int for z in q):
   print('unsupported address or reply');sys.exit()
  r.feed(a,q)
  if r.conflict:break
  i=p.addr.index(a)
  if not p.used[i]:p.add(i,q)
 ans=r.verdict()
 if ans['status']=='open' and len(r.replies)<4:
  i,why=p.pick('C');ans['next']=p.addr[i];ans['rule']=why
 print(json.dumps(ans))
