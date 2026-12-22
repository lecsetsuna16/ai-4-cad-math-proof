"""Verify the full finite menu tree, not just its measured path. Pure stdlib.
Do not import the floating proposer. Also verify the observed paths with the
archived source oracles and recompute the task decisions."""
from Lab24 import source
from Locate24 import *
def read_trace(row,c,h,cost):
 data=row['summary'];p=data['depth']
 D=dict(zip(c.addr,[[round(x)for x in a]for a in h]))
 assert len(row['log'])==data['queries'] and data['all_reply_bits']==84*data['queries']
 for stage,n,a,b,r in row['log']:
  t=(F(a),F(b))
  assert t not in D and all(0<x<1 and (1<<p)%x.denominator==0 for x in t)
  assert cost(t)==r
  D[t]=r
 return D
def family(B,forest):
 w=[2750000,6800000,2750000]
 fixed=set(anchor);d=10**8;depths=[]
 for i,root in enumerate(forest):
  j,a=divmod(i,3)
  def audit(node,left,right):
   assert left<=right
   if node is None:
    assert right-left<=w[a]
    return 0
   x,y,m,l,u,p,q=node
   assert 0<x<N and 0<y<N and left<l<=u<right
   v=uv((x,y));fixed.add(v)
   A=B.leverage(v);h=B.pred(v)[a]
   rest=sum(abs(t)for k,t in enumerate(A)if k!=j)*half
   # Worst possible competing coordinates. Both inequalities include half ties.
   assert A[j]>0
   assert A[j]*F(l,d)+h+rest<=m+half<=A[j]*F(u,d)+h-rest
   return 1+max(audit(p,left,u),audit(q,l,right))
  depths.append(audit(root,-d//2,d//2))
 assert len(forest)==42 and F(232,100)**2*sum(F(z,d)**2 for z in w)<(B.c.m/4)**2
 return 14+sum(depths),1+max(depths),len(fixed)
def local(B,S,proof):
 out=[]
 for i,q in enumerate(proof['tree']):
  l,r=-50000000,50000000
  while q:
   x,y,m,a,b,s,t=q
   z=S.ask(uv([x,y]),'local',1)
   if z[i%3]<=m:r=b;q=s
   else:l=a;q=t
  out.append([l,r])
 assert out==proof['posterior']
 return local_result(B,out,F(1,4),'review')
def go():
 count=0;stats=[];done={}
 for mode in ('local','174'):
  for n,r in enumerate(load('Trace'+mode+'-24.json.gz')):
   s=r['summary'];role=('anchor','opposite')[n%2]
   c,W,h,oracle=source(n//2,role)
   D=read_trace(r,c,h,oracle)
   B,S=start(c,W,h,lambda q:D[q],s['depth'])
   if mode=='local':
    forest=r['proof']['tree'];key=(s['M'],str(B.r))
    if key not in done:done[key]=forest,family(B,forest)
    Z,(cost,depth,m)=done[key]
    assert Z==forest and cost==s['ceiling_asked'] and depth==r['proof']['conditional_rounds'] and m==s['static_after_pilot']
    decision=local(B,S,r['proof'])
   else:
    J=locate(B,S,s['depth'])
    assert json.loads(json.dumps(J,default=str))==r['proof']['brackets']
    decision=estimate_all(B,J,F(s['gamma']),'review')
   assert {(F(a),F(b))for _,_,a,b,_ in S.log}==set(D)-set(c.addr)
   assert json.loads(json.dumps(decision,default=str))==r['result'] and decision['label']==('pass'if n%2==0 else'fail')
   count+=1;print('PASS',mode,c.M,role,len(S.log),decision['label'],flush=True)
 print('PASS',count,'trajectories,',len(done),'whole conditional forests')
if __name__=='__main__':go()
