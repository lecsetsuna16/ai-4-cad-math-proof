"""Minimal public client. One G,W,T,D packet, reports on the declared menu. No truth files."""
import argparse,json
from Select20 import load,phi
from Policy21 import State,act,Verify,nm,PLANS
from Run21 import frozen
def main():
 frozen();p=argparse.ArgumentParser()
 p.add_argument('packet',help='unique prefix of a visible packet digest in Public-20')
 p.add_argument('history',nargs='*',help='[[integer u,integer v],[integer nm X,Y,Z]]')
 p.add_argument('--rule',choices=tuple(PLANS),default='F')
 p.add_argument('--vectors',action='store_true')
 z=p.parse_args();U=load()
 ids=[t for t in U['jobs']if t.startswith(z.packet)]
 if len(ids)!=1:p.error('missing or non-unique visible packet')
 j=U['jobs'][ids[0]];g=U['geo'][j['geom']]
 if j['pre']!='open':print(json.dumps(dict(inherited=j['pre'])));return
 s=State(j,g,z.rule in 'BC')
 for a in z.history:
  coord,r=json.loads(a)
  if coord not in g['addresses']or len(r)!=3 or any(type(t)!=int for t in r):p.error('invalid measurement')
  if any(g['addresses'][i]==coord and q==r for i,q in s.hist):continue
  s.add(coord,r)
  if s.proof.conflict:break
 Y=s.verdict(False)
 print(json.dumps(dict(status=Y['status'],count=len(s.hist),reason=Y.get('reason'),leaf_count=len(Y.get('cover',[])))))
 if Y['status']!='open' or len(s.hist)>=len(g['addresses']):return
 m=phi(g,len(j['X']))
 i,why,b=act(j,g,m,s.hist,z.rule)
 where=g['addresses'][i]
 out=dict(request=['Q',*where],reason=why,units='UV / 65536; X Y Z in nm')
 if b:
  out.update(witness_search=b['status'],rays=len(b.get('rays',[])))
  if b.get('rays'):
   v=Verify(j,g);G=b['anchor'];f=v.point(G,i)
   out.update(finite_ties=b['rank']['finiteTies'],anchor_nm=nm(f,v.M),
    alternatives=[dict(excess_site=v.ids[c['k']],lower_nm=c['peak_nm'],mode=c['mode'],
      predicted_nm=nm(v.point(c['end'],i),v.M))for c in b['rays']])
   if z.vectors:out['proof']=b
 print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':main()
