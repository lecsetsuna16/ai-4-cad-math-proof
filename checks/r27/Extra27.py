"""Hidden trim control, new ties, and geometric compatibility. Offline only."""
from Bench27 import *
from Joint27 import direct
from Wire27 import head,deploy
def main():
 sources=trials()[1]
 assert sources[0]==[3-2*G,F(0),2]and sources[1]==[3-38*G,20*G,2]
 for k in json.loads((D/'Plans-27.json').read_text())['plans']:
  p=fetch(k);N=1<<p['p'];d=deploy(head(k))
  d['knots']=[list(x)for x in d['knots']]
  for key in ('K','b','knots','p','alpha','first_column','bands','guard','budget'):assert d[key]==p[key]
  for q in [F(0),F(1,3),F(9,10),F(1)]:
   for w in [F(0),F(1,64),F(1,3),F(5,8),F(1)]:
    u,v=warp(p,N*q,N*w)
    assert inverse(p,u,v)==(N*q,N*w)
  for h,L in enumerate(p['bands']):
   for t in [0,L['slots']-1,(L['slots']-1)//2]:
    a,y=place(p,h,t);u,v=address(p,*a)
    assert (u,v)==direct(k,*a) and u/4<v
 X=[3+2*G,F(0),2]
 def ok(u,v,cut):return v>=u/4 and (not cut or u+v<=2-2*G)
 old=list(product([F(i,32)for i in range(8,25)],repeat=2))
 assert len(old)==289 and all(ok(*q,True)for q in old)
 V=1-F(1,2**26)
 assert ok(V,V,False) and not ok(V,V,True)
 assert dot(row(V,V),X)>5+G
 assert truthB(X)==5+2*G
 assert dot(row(F(1),1-2*G),X)==5-2*G
 P=fetch();d,L,J=ask_B(P,callB(P,*X))
 assert d=='fail'and all(ok(*address(P,i,j),True)for t,i,j,r in L)
 # Every used measurement is also legal in the second world. The receiver
 # that wrongly assumes complete trim would incorrectly reject it.
 save('Trim-27.json',dict(xyz=X,core='8..24 divided by 32 on both axes',cut='U+V<=2-2gamma',
      witness=[V,V],lower=dot(row(V,V),X),old_answers=len(old),wrong_if_assumed=d,plan='15-10000',log=L))
 print('PASS chart inverse and active addresses, 289+%d common points, hidden trim conflict'%len(L))
if __name__=='__main__':main()
