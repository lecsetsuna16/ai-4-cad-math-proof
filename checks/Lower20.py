from Opposite20 import *
from collections import Counter
if __name__=='__main__':
 D=data('Obstacles');C=Counter();assert len(D)==26
 for h,b in D.items():
  if not b:continue
  j=U['jobs'][h];g=U['geo'][j['geom']];assert not j['D']
  check_geo(j,g,h)
  Q,d=dec(j);X=list(map(point,b['xyz']));W=point(b['w'])
  encode(j,X,W);safe(j,g,X,W)
  def delta(f,v):return [x-y for x,y in zip(at(g,f,X,v)[0],at(g,f,Q,d)[0])]
  checked=set()
  for s in ['A','C','AC']:
   if s not in b:continue
   alt=point(b[s]['alt']);encode(j,X,alt)
   for key in s:
    tr=TRACE[h][key]['path']
    assert len(tr)==4
    for a,y,_ in tr:
     assert a in g['addresses']
     for v in (W,alt):assert [round(t*10**6)for t in delta(a,v)]==y
    checked.add(key)
   u=b[s]['uv'];assert u in g['addresses']
   assert [round(t*10**6)for t in delta(u,alt)]==b[s]['reply']
   assert sum(x*x for x in delta(u,alt))>F(j['t'],1000)**2
   C[s]+=1
  assert checked=={'A','C'}
  print('PASS',h[:10],list(b)[-1])
 print(C)
