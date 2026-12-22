"""Independent certificate checker. Only Python standard library. No solver, generator or polynomial module."""
from fractions import Fraction as F
from math import comb
from itertools import product
from pathlib import Path
from collections import Counter
import json,sys
if not __debug__:raise RuntimeError('enable assertions')
D=Path(__file__).resolve().parent
def convert(v):
 if isinstance(v,list):return [convert(x)for x in v]
 if isinstance(v,dict):return {k:convert(x)for k,x in v.items()}
 if isinstance(v,str):
  try:return F(v)
  except ValueError:pass
 return v
def read(n):return convert(json.loads((D/n).read_text(encoding='utf8')))
H=F(1,2);R=F(1,4);UNIT=F(100000)
def val(p,t):return sum(a*t**i for i,a in enumerate(p))
def xyz(x,y,j,slope,K,w):
 u=x-j;z=4*u*(1-u)*y*(1-y);d=1+(w-1)*z
 return [d,UNIT*x*d,UNIT*y*d,slope*u*u*d,K*w*z]
def cube(n,t):return [comb(n,k)*(1-t)**(n-k)*t**k for k in range(n+1)]
nodes=[(x,y,[s*t for s,t in product(cube(4,x),cube(3,y))])for x,y in product([F(i,4)for i in range(5)],[F(i,3)for i in range(4)])]
def verify_net(f,j,model):
 a,b,c,d=f['register'];assert (b-a)*(d-c)>0
 ws=[z[j]for z in model['weights']];h,k=model['supports'][j]
 scales=set()
 assert len(f['net'])==len(ws)
 for net,w in zip(f['net'],ws):
  assert len(net)==20 and min(q[0]for q in net)>0
  rho=net[0][0]/xyz(a,c,j,h,k,w)[0];scales.add(rho)
  # Exact unisolvent check for all five homogeneous polynomials.
  for u,v,B in nodes:
   coords=xyz(a+(b-a)*u,c+(d-c)*v,j,h,k,w)
   assert all(sum(p*s for p,s in zip(Q,B))==rho*x for Q,x in zip(zip(*net,strict=True),coords,strict=True))
 assert len(scales)==1 and min(scales)>0
def edges(v):
 return [(x,y)for x,y in zip(v,v[1:]+v[:1])]
def expectations(m):
 c=m['c'];a,b,d=m['L'];k=m['cuts']
 u=(c-R,H);v=(c+R,H);l=(c,H-R);t=(c,H+R)
 # Walk expected retained regions from physical corners. No fitted curve IDs.
 inner=[(a,b),(a,b+2*d),(a+d,b+2*d),(a+d,b+d),(a+2*d,b+d),(a+2*d,b)]
 circles=[v,l,u,t]
 table={}
 r=[(1,0),(2,0),(2,F(3,4)),(F(7,4),F(3,4)),(F(7,4),1),(1,1)]
 if k:r.extend((1,vv)for vv in k[:2])
 table[1,2,0,1]=[r]
 if not k:
  table[0,1,0,1]=[[(0,0),(1,0),(1,1),(0,1)],inner,circles]
 else:
  assert k[0]==H
  table[0,1,H,1]=[[(0,H),u,t,v,(1,H),(1,1),(0,1)]]
  y=k[1]if len(k)>1 else 0
  if y:
   x=k[2];assert 0<x<a and b+2*d<y<R
   table[0,x,0,y]=[[(0,0),(x,0),(x,y),(0,y)]]
   table[x,1,0,y]=[[(x,0),(1,0),(1,y),(x,y)],inner]
  table[0,1,y,H]=[[(0,y)]+([(x,y)]if y else [])+[(1,y),(1,H),v,l,u,(0,H)]]+([]if y else[inner])
 return table,set(edges(circles))
def verify_shell(o,s):
 assert o['units']=='um' and o['frame']==UNIT and o['orientation']=='up' and o['latent']=='one common simplex'
 m=s['model'];c=m['c'];vert=list(map(tuple,o['vertices']));vis={};boundary,circle=expectations(m)
 assert len(set(vert))==len(vert) and c in [H,F(3,8)]
 a,b,d=m['L'];assert 0<d and a>0 and b>0 and max(a,b)+2*d<R
 assert m['supports'][0]==[0,24]and m['supports'][1][1]==20 and m['supports'][1][0]>0
 assert all(F(4,5)<=x<=F(8,5)for pair in m['weights'] for x in pair)
 counts=Counter();extra=0
 for i,f in enumerate(o['faces']):
  l,r,p,q=f['register'];box=(min(l,r),max(l,r),min(p,q),max(p,q))
  assert box==tuple(m['boxes'][i])
  shape=boundary.pop(box);j=int(box[0]>=1);assert i in m['groups'][j]
  verify_net(f,j,m)
  expected=[set(edges(t))for t in shape]
  extra+=len(f['loops'])-1
  for ring in f['loops']:
   trace=[]
   for key,dir,pc in ring:
    assert dir in(1,-1)
    z=o['edges'][key];tail,head=[vert[t]for t in z['ends']];counts[key]+=dir
    e=(tail,head)if dir==1 else(head,tail)
    trace.append(e);vis.setdefault(key,[]).append(j)
    crv=z['plane'];isarc=e in circle
    assert len(crv)==len(pc)==3 and all(len(g)<=3 for g in crv+pc)
    assert crv[2]==pc[2]==([1,0,1]if isarc else[1])
    for w in (F(0),H,F(1)):
     x,y,k=[val(g,w) for g in crv]
     X,Y,L=[val(g,w) for g in pc]
     assert (x,y)==(l*L+(r-l)*X,p*L+(q-p)*Y)
     if isarc:
      assert dir==-1
      # tan-half-angle arc in its positive parameter orientation.
      assert (x,y)==tuple(vv*k+(v0-vv)*(1-w*w)+2*(v1-vv)*w for vv,v0,v1 in zip((c,H),tail,head))
     else:assert (x,y)==tuple(v0+(v1-v0)*w for v0,v1 in zip(tail,head))
    # Interpolation proof in the curve parameter, independent of surface interpolation.
    # For lines h=1 use the same generous degree bound.
    assert len(z['xyz'])==len(m['weights'])
    h,K=m['supports'][j]
    for net,wt in zip(z['xyz'],m['weights']):
     assert len(net)==4 and all(1<=len(a)<=13 for a in net)
     for y0 in range(13):
      w=F(y0,12);x,y,k=[val(g,w)for g in crv]
      D0,X,Y,V,Z=xyz(x/k,y/k,j,h,K,wt[j])
      assert [val(g,w)for g in net]==[k**6*s for s in [X,Y,V+Z,D0]]
   assert all(a[1]==b[0]for a,b in edges(trace)) and len(trace)==len(set(trace))
   assert set(trace) in expected
   expected.remove(set(trace))
  assert not expected
 assert not boundary and set(vis)==set(o['edges'])
 assert set(sum((e['ends']for e in o['edges'].values()),[]))==set(range(len(vert)))
 assert len(vert)-len(vis)+len(o['faces'])-extra==-1
 for k,g in vis.items():
  assert 1<=len(g)<=2 and (len(g)==1 or counts[k]==0)
  typ='rim'if len(g)==1 else 'physical'if g[0]!=g[1]else 'artificial'
  assert k in m['anatomy'][typ]
def convex(m,w):
 assert all(0<=i<len(m['weights'])and a>=0 for i,a in w)and sum(q for i,q in w)==1
 return tuple(sum(m['weights'][i][k]*q for i,q in w)for k in range(2))
def independent(x,y,m):
 if not(0<=x<=2 and 0<=y<=1)or x>F(7,4)and y>F(3,4):return False
 if (x-m['c'])**2+(y-H)**2<F(1,16):return False
 a,b,d=m['L']
 return not(a<x<a+2*d and b<y<b+2*d and (x<a+d or y<b+d))
def decision(s,k):
 m=s['model'];d=s['decision']
 c=m['c'];z=F(1035,931)if c==H else F(49,57)
 assert d['threshold']==[z,1]
 def f(w):return max(24*w[0]/((F(207,49)if c==H else F(49,15))+w[0]),20*w[1]/(3+w[1]))
 X=m['weights'];assert all(min(x)==F(4,5) for x in zip(*X))
 assert d['maximum']==max(map(f,X))==f(convex(m,d['high']))
 # Direct analytic cross-check of the lower envelope, including equality.
 lower,upper=d['min_range'];assert 0<upper-lower<F(1,2**35)
 if k in ('opposite','cross','exact'):
  S={'opposite':F(12,5),'cross':F(2),'exact':1+F(1035,931)}[k]
  assert all(sum(x)==S for x in X)
  assert (S-F(4,5),F(4,5))in list(map(tuple,X))and (F(4,5),S-F(4,5))in list(map(tuple,X))
  feasible=S<=z+1
  def caps(t):return [(F(207,49)if c==H else F(49,15))*t/(24-t),3*t/(20-t)]
  def ok(t):return min(caps(t))>=F(4,5)and sum(caps(t))>=S
  assert not ok(lower) and ok(upper)
 else:
  assert [F(4,5),F(4,5)]in X
  assert lower<f([F(4,5),F(4,5)])<=upper
  feasible=True
 label='reject'if not feasible else 'pass'if d['maximum']<=5 else 'both'
 assert d['label']==label
 if feasible:assert f(convex(m,d['pass_vertex']))<=5
 else:
  assert d['proof']['positions']==2
  limits={}
  for i,h,x,y in d['proof']['witness']:
   assert independent(x,y,m)and 0<x-i<1 and 0<y<1
   p=4*(x-i)*(1-x+i)*y*(1-y)
   assert h==5*(1-p)/(((20 if i else 24)-5)*p)
   limits[i]=h
  assert len(limits)==2 and sum(limits.values())<S
def run():
 raw,sol,labels=map(read,['Input30.json','Solution30.json','Key30.json'])
 for a,b,key in zip(raw,sol,labels,strict=True):
  verify_shell(a,b)
  assert b['model']['c']==key[1]
  decision(b,key[2])
 overlay=read('Overlay30.json')
 for i,j,z in overlay:
  x=sol[i]['model'];y=sol[j]['model']
  if z['result']=='trim differs':
   assert x['c']!=y['c']and independent(R,H,x)!=independent(R,H,y)
  elif z['result']=='family differs':
   assert sorted(set(map(min,zip(*x['weights']))))==sorted(set(map(min,zip(*y['weights']))))
   assert all(max(e)==F(8,5)for P in (x,y)for e in zip(*P['weights']))
   # A missing vertex may point either way. Use a separating linear functional.
   assert all(a==b for a,b in x['weights'])
   src,tgt=(x,y)if z['side']==0 else (y,x)
   w=z['missing']
   assert w in src['weights']
   assert any(a*w[0]+b*w[1]>max(a*r+b*s for r,s in tgt['weights']) for a,b in product((-1,0,1),repeat=2))
  else:
   assert x['c']==y['c']and x['L']==y['L']and x['supports']==y['supports']
   for a,b,name in [(x,y,'forward'),(y,x,'back')]:
    assert [tuple(t)for t in a['weights']]==[convex(b,t)for t in z[name]]
   for f,g,l,r,p,q,d in z['cells']:
    A=x['boxes'][f];B=y['boxes'][g]
    assert (l,r,p,q)==(max(A[0],B[0]),min(A[1],B[1]),max(A[2],B[2]),min(A[3],B[3]))
    assert d==(l<r)+(p<q)
   assert sum((r-l)*(q-p)for f,g,l,r,p,q,d in z['cells'])==2
 print('PASS independent',len(sol),'shells,',len(overlay),'comparisons. Each net node/edge coefficient checked by exact unisolvence.')
if __name__=='__main__':run()
