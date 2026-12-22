"""Second policy on the frozen chart. Only for sources promising |E-5| >= gamma.
No change to the strict-review contract or to the discovery process.
"""
from Policy28 import *
from Discover28 import gamma,model
from Bench28 import oracle
from Compare28 import pair
from Joint28 import vertex_bounds
from collections import Counter
def proof(P):
 a,b=P['bands']
 assert P['gain']>0 and a['slope_floor']>0 and b['slope_floor']>0
 assert P['Y']<min(mval(P,1,b['C']*P['K']),-mval(P,1,0))
 radius=(a['width']+b['width']/2+a['err']+b['err'])/P['gain']
 assert radius<gamma
 assert P['K']*a['C']<=65536
 return radius
def ask16(P,ask):
 Y=P['Y'];l0=floorcut(P,0,-Y);r0=floorcut(P,0,Y)+1
 def key(k):return -Y if k==l0 else Y if k==r0 else mval(P,0,k)
 l,r=l0,r0;log=[]
 def test(b,k):
  i,j=index(P,b,k);v=ask(i,j)
  assert len(v)==3 and all(type(x)==int for x in v) and v[1:]==[0,0]
  log.append([i,j,v]);return v[0]>P['bands'][b]['t']
 while r-l>2:
  k=(l+r)//2
  if test(0,k):r=k
  else:l=k
 target=(key(l)+key(r))/2
 k=floorcut(P,1,target)
 k=min([k,k+1],key=lambda i:abs(mval(P,1,i)-target))
 bad=test(1,k)
 other=l if bad else r
 pack=[q for q in log[:-1]if (q[0],q[1])==index(P,0,other)]+log[-1:]
 assert 1<=len(pack)<=2 and len(log)<=16
 return 'fail'if bad else 'pass',log,pack
def main():
 out={};bank=get('Sources-28.json')
 for name in ('B','C1','C2'):
  P=read_plan(name);r=proof(P);M=model(name);n=Counter();w=[]
  for j,t in enumerate(bank[name]+pair(name)):
   x=list(map(F,t));e=dot(M.c,x)
   if abs(e)<gamma:continue
   y,log,q=ask16(P,oracle(P,M,x))
   L,U=vertex_bounds(name,q)
   assert L<=e<=U
   assert y=='fail'and L>-gamma and e>=gamma or y=='pass'and U<gamma and e<=-gamma
   if j>=len(bank[name]):w.append(dict(label=y,log=log,short=q,interval=[L,U]))
   else:n[y,len(log)]+=1
  out[name]=dict(radius=r,samples=[[k,q,v]for (k,q),v in n.items()],witnesses=w)
  print('hard promise',name,float(r),sum(n.values()),sum(k*v for (_,k),v in n.items()),n)
 assert int(F(1998,100000)/(F(912,100)*gamma))==21907
 assert F(455,100)*2<F(912,100)
 assert 2*21907>2**15
 dump('Promise-28.json',out)
if __name__=='__main__':main()
