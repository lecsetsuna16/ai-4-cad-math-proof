"""The ignored control changes a real integer reply. It stays inside the original joint box."""
from Policy28 import *
from Discover28 import model
from Bench28 import oracle
from Lower28 import combos
P=read_plan('C1');M=model('C1')
result=[]
for h,band in enumerate(P['bands']):
 k=floorcut(P,h,F(0));a=index(P,h,k)
 u,v=address(P,*a)
 X=[combos(0,0,0,t)for t in (F(-1,200),F(1,200))]
 assert all(max(map(abs,x))<=F(1,400)and sum(x)==0 for x in X)
 responses=[oracle(P,M,x)(*a)for x in X]
 assert responses[0][0]<band['t']<responses[1][0]
 assert mval(P,h,k)<0
 # The best constant fit cannot replace the common affine mask at the fixed guard.
 def pZ(e):return (e[1]-4*e[0]/(3+e[0]))/(2*e[0]*(1-e[0]))
 l,r=map(pZ,band['ends'])
 raw=abs(l-r)/200
 assert raw>P['guard']
 result.append(dict(address=a,nominal=mval(P,h,k),uv=[u,v],rows=X,answers=responses,constant_mask_floor=raw))
 print(a,responses,'minimax normalized Z drift for any constant surrogate >=',float(raw))
dump('Stress-28.json',result)
