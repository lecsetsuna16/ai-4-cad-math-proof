"""Offline lower bounds for actually observed BAD paths. Not an acquisition strategy.
No extra numerical libraries. Each witness matches a whole iso-v curve (one curve per witness).
"""
from Pair25 import *
from Lab24 import scene,other
from Verdict24 import verdict
from types import SimpleNamespace
def amplitude(k,s,i):
 if k==0:return [0,145,0]
 if i<6:return [0,530,0]
 return [-1400,245,1646]if s else [0,520,521]
limits=[(F(116,100),F(121,100)),(F(204,100),F(211,100))]
def verify(k):
 c,X,W,h,b=scene(k);M=c.M
 z=other(c,X,W,b,get('Pairs-24.json')[2+k])
 R=actual(c,W,z);D=reference(c)
 T=init(M);assert T.W==W and list(T.old.values())==h
 s=load('Tracelocal-24.json.gz')[2*k+1]
 assert all(displacement(R,D,q)==r for q,r in T.old.items())
 assert all(c.k(v)==[0,0]or tuple(c.k(v))==(0,0)for v in c.Y)
 old={};ratios=[[],[]]
 for _,_,u,v,a in s['log']:
  q=F(u),F(v)
  assert [round(t)for t in displacement(R,D,q)]==a
  i,j=[int(x*N)for x in q];assert q==uv((i,j)) and (i,j)not in old
  old[i,j]=a
  r,t=c.k(q[1]);sid=int(q[1]>half)
  assert t and limits[sid][0]<=r/t<=limits[sid][1]
  ratios[sid].append(r/t)
 # Matching one of these reports does not require the 'bad' source:
 # the ratio b=K1(v)/K2(v) kills the change exactly for all u on this line.
 endpoints=[]
 for sid in range(2):
  for ratio in limits[sid]:
   out=[]
   for j,row in enumerate(z):
    s0,t=c.K[j%19]
    nr=[u+(s0-ratio*t)*a/W[j]for u,a in zip(row,amplitude(k,sid,j//19))]
    d=[abs(x-y)/g for x,y,g in zip(nr,c.Q[j],c.s)]
    assert max(d)<half and sum(d)<F(3,4)
    out.append([u*W[j]for u in nr])
   # Add a 0.25001 nm safety reserve to the norm enclosure.
   bump=F(25001,100000)
   res=verdict(SimpleNamespace(c=c,W=W),out,[bump,F(0),F(0)],F(1,4),'review')
   high=F(res['E_interval'][1])
   assert res['label']=='pass'and high<=M and F(res['radius_nm'])>=bump
   endpoints.append(dict(ratio=ratio,certified_upper_nm=high-bump,cells=res['cells']))
 # The higher-precision corner of the old proof is only a search hint for v.
 # Test actual row pairs using the old free history alone.
 vstar=round(F(s['result']['low_corner'][1])*N)
 best=[]
 for i in sorted({x for x,y in old}):
  js=sorted(j for x,j in old if x==i)
  if len(js)<2:continue
  for j,l in combinations(js,2):
   rows=[[i,t,old[i,t]]for t in (j,l)]
   if i not in [1,N-1]:continue
   a=certify(T,rows,vstar)
   best.append((a,rows))
 low,rows=max(best);assert low>M*M
 pkt=dict(tau=M,rows=rows,evaluate_v=vstar)
 # A different point identifies the bad source by a single read on a larger menu.
 # This is offline, NOT free information for online algorithms.
 on=[]
 for i,j in product([1,N-1],range(vstar-25,vstar+26)):
  if (i,j)in old:continue
  a=displacement(R,D,uv((i,j)));r=list(map(round,a))
  lo=sum(max(0,abs(t)-half)**2 for t in r)
  on.append((lo,i,j,r,dot(a,a)))
 one,i,j,r,ideal=max(on)
 assert one>M*M and max(w[-1]for w in on)>(M+F(1,4))**2
 obs=max(on,key=lambda w:w[-1])
 out=dict(M=M,observations=len(old),distinct_v=len(set(v for u,v in old)),
       ranges=[[min(x),max(x)]for x in ratios],pass_endpoints=endpoints,
       bad_witness=[obs[1],obs[2],sqrt9(obs[4])],
       lower_two=sqrt9(low),outside_one=[i,j,r,sqrt9(one)])
 print(M,len(old),rows,vstar,float(out['lower_two']),out['outside_one'],flush=True)
 return pkt,out
def main():
 pkt,out=zip(*(verify(k)for k in [0,1]))
 write('Pair-25.json',pkt);write('Pool-25.json',out)
if __name__=='__main__':main()
