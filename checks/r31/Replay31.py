"""Offline source service. Uses the analytic shell and cross-checks the R30 control
nets for the two selected designs. The online part receives only the public header and callbacks."""
from Atlas31 import *
from math import comb
from collections import Counter
def raw(o,X,Y,w):
 def base(n,t):return [comb(n,i)*t**i*(1-t)**(n-i)for i in range(n+1)]
 # layer order is read only on the evaluation side
 ref=next(i for i in o['faces'] if min(i['register'][:2])==1)
 order=[]
 for n in ref['net']:
  g=[x*y for x,y in product(base(4,H),base(3,H))]
  E=sum(p[4]*x for x,p in zip(g,n))/sum(p[0]*x for x,p in zip(g,n))
  order.append(3*E/(20-E))
 s=(w-order[0])/(order[1]-order[0]);assert 0<=s<=1
 res=[]
 for f in o['faces']:
  l,r,d,h=f['register']
  u=(X-l)/(r-l);v=(Y-d)/(h-d)
  if not(0<=u<=1 and 0<=v<=1):continue
  K=[x*y for x,y in product(base(4,u),base(3,v))]
  V=[sum(k*((1-s)*x+s*y)for k,x,y in zip(K,c,t))for c,t in zip(*[zip(*n)for n in f['net']])]
  assert (V[1]/V[0],V[2]/V[0])==(100000*X,100000*Y)
  res.append(V[4]/V[0])
 assert res and len(set(res))==1
 return res[0]
def source_run(z,chart,i,w,signs,adaptive=True,o=None):
 log=[];rho=F(z['rho'],U);eta=z['eta'];c=C[i]
 def qual(xy):
  q=[x+rho*s for x,s in zip(xy,signs[:2])]
  r= int((q[0]-c)**2+(q[1]-H)**2>z['radius']**2)
  log.append(dict(query='J',address=xy,actual=q,answer=r))
  return r
 def height(h,src,q):
  j=len(log);t=(-1)**j
  x,y=[v+rho*s*t for v,s in zip(q,signs[:2])]
  assert (x-c)**2+(y-H)**2>z['radius']**2 and 0<x-h<1
  B=4*(x-h)*(1-(x-h))*y*(1-y)
  u=zval(B,z['K'][h],w)
  if o:assert raw(o,x,y,w)==u
  e=t*signs[2]*eta;r=round(u+e)
  log.append(dict(query='Z',panel=h,local=src,registered=q,actual=[x,y],ideal=u,offset=e,answer=r))
  return r
 label=run(chart['bits'],qual,height,adaptive)
 actual=peak(z,i,w)
 assert (label=='pass'and actual<=5) or (label=='reject'and actual>5) or (label=='review'and abs(actual-5)<z['gamma']and z['contract']=='review')
 return dict(hypothesis=[c,w],true_peak=actual,verdict=label,trace=log)
def main():
 counts=Counter();examples=[];nets=load('Shells31.json')
 for pool,data,filename in [('dev','Dev31.json','DevChart31.json'),('test','Public31.json','NewChart31.json')]:
  for j,(z,L)in enumerate(zip(load(data),json.loads(Path(filename).read_text(encoding='utf8')))):
   for at,p in enumerate(L):
    for i in range(2):
     l,t,h=levels(z,i)
     for w in z['bounds']+[l,h]+([]if z['contract']=='hard'else[(l+t)/2,t,(t+h)/2]):
      for ss in list(product((-1,1),repeat=3))+[(0,0,0)]:
       for adaptive in [True,False]:
        save=pool=='dev' and j<=1 and at==0 and ss==(1,-1,1)and adaptive
        r=source_run(z,p,i,w,ss,adaptive,nets[i]if save else None)
        counts[pool,z['contract'],adaptive,r['verdict']]+=1
        if save:examples.append(dict(group=j,**r))
 print('PASS',sum(counts.values()),'executions;',len(examples),'with raw control checks.',dict(counts))
 dump('Trace31.json',examples)
 dump('Counts31.json',[[*k,v]for k,v in sorted(counts.items())])
if __name__=='__main__':main()
