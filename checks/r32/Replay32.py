"""Offline evaluation, independent exact surfaces, receiver and first-run validation."""
from Audit32 import *
import Receive32 as rc
from collections import Counter
from Wire32 import plan
def netvalue(net,x,y,i):
 u=x/2;v=2*y-i
 U=[comb(4,k)*u**k*(1-u)**(4-k)for k in range(5)]
 V=[(1-v)**3,3*v*(1-v)**2,3*v**2*(1-v),v**3]
 h=[a*b for a,b in product(U,V)]
 return [sum(p*r for p,r in zip(h,k))for k in zip(*net[i])]
def certify(d,net):
 assert net[0][3::4]==net[1][0::4]
 for i in (0,1):
  assert len(net[i])==20 and all(len(k)==7 and k[0]>0 for k in net[i])
  # Different unisolvent sets from the generator. Check (4,3) tensor polynomial identities.
  for j,k in product(range(5),range(4)):
   x=F(2*j+1,5);y=(F(2*k+1,8)+i)/2
   v,a,b,w=plane(d,x,y)
   assert netvalue(net,x,y,i)==[w,w*100000*x,w*100000*y,(5000*(x-1)**2+(2500+1500*i)*(y-H)**2)*w,v,a,b]
def replay(pk,z,net,s,t,k):
 path=[];hist=[]
 for step in range(4):
  a=rc.query(pk,hist)
  if 'result'in a:break
  x,y=a['registered'];assert legal(z,x,y)
  q=F(z['rho_um'],100000);b=F(z['eta_nm'],1000)
  X=x+q*k[0]*(-1)**step;Y=y+q*k[1]
  h=netvalue(net,X,Y,a['strip'])
  assert (h[1],h[2])==(h[0]*100000*X,h[0]*100000*Y)
  v=(h[4]+s*h[5]+t*h[6])/h[0]
  e=b*k[2]*(-1)**step;n=round0(v+e)
  path.append(dict(ask=a,actual=[X,Y],ideal=v,err=e,answer=n));hist.append(n)
 else:raise RuntimeError('budget')
 label=a['result']
 assert label=='pass' and s<=0 or label=='reject' and s>0 or label=='review'and z['contract']=='review' and abs(s)<z['gamma']
 return dict(s=s,t=t,E=5+s,path=path,result=label)
def independent_trials():
 cases=read('Cases32.json')
 results=json.loads(Path('First32.json').read_text(encoding='utf8'))
 proofs=[]
 for i,(d,r0)in enumerate(zip(cases,results,strict=True)):
  r=parse(r0);z=r['opt'];checkmodel(d);inner(d,z['cut'])
  for method in ['uniform','gain','peak','scalar']:
   h=r[method]
   assert all(legal(d,*q)for q in h['pair'])
   if h['status']=='collision':
    for j,(s,t)in enumerate(h['witness']):
     assert -1<=t<=1 and s==(2*j-1)*d['gamma']
     assert all(k in rng(corners(d,q),s,t,F(d['eta_nm'],1000))for q,k in zip(h['pair'],h['answer']))
   else:verify_pair(d,h['pair'],h['pm'])
  if 'xy'in z:
   B=r0['chart'];g=plan(B)
   assert set(g[4].values())=={tuple(k)for k in z['xy']}
   assert all(legal(d,*q)for q in z['xy'])
   verify_pair(d,z['xy'],z['eta_pm'])
   proofs.append(coarse(d,z['b']-1))
  else:proofs.append(coarse(d,d['b']))
  print('verified frozen case',i,proofs[-1]['b'])
 write('TrialAudit32.json',proofs)
def verify_pair(d,xy,pm):
 V=[corners(d,q)for q in xy]
 W=d['limit'];e=F(pm,10**6)
 assert e>=F(d['eta_nm'],1000)
 ranges=[]
 for M in V:
  L=[rng(M,s,t,e)for s,t in product((-W,W),(-O,O))]
  ranges.append(range(min(r.start for r in L),max(r.stop for r in L)))
 for a in product(*ranges):assert len(status(d,list(zip(xy,a)),e))<=1
def main():
 ds=read('Dev32.json');nets=read('Net32.json')['panels'];certify(ds[0],nets)
 p=json.loads(Path('Packet32.json').read_text(encoding='utf8'))
 for z,k in zip(p,read('Actual32.json').values()):
  for m in k['leaves']:
   hist=[]
   for pt,val in m['path']:
    assert tuple(pt)==rc.query(z,hist)['registered']
    hist.append(val)
   assert rc.query(z,hist)=={'result':m['label']}
 counts=Counter();example=[]
 for i,d in enumerate(ds):
  for s in [-d['limit'],-d['gamma'],d['gamma'],d['limit']]+([Z,-F(1,100),F(1,100)]if i else []):
   for t in [F(j,4)for j in range(-4,5)]:
    for k in [(-1,1,-1),(1,-1,1),(0,0,0)]:
     a=replay(p[i],d,nets,s,t,k)
     counts[(i,a['result'],len(a['path']))]+=1
     if k==(1,-1,1)and t in [-1,0,1]:example.append(dict(run=i,**a))
 print('PASS raw net and',sum(counts.values()),'paths',counts)
 write('Trace32.json',dict(counts=[[*k,v]for k,v in counts.items()],examples=example))
 independent_trials()
if __name__=='__main__':main()
