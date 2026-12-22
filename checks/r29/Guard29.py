"""Independent post-freeze stress: decision proof transfer under additional native rounding.
The two protocols use precisely the SAME updated chart, guard, policy and source.
"""
from Policy28 import *
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
G=F(1,10**7);Q=2**34
def bisect(P,k,b):
 a,c=P['bands'];der=[F(313,100),F(211,100)]
 drift=[max(x,1/x)/2**(1+b)for x in k]
 sigma=sum(x*y for x,y in zip(drift,der))
 extra=sigma*(a['Dmax']+c['Dmax'])/P['lambda_min']
 guard=P['guard']+extra
 r=P['radius']+2*extra/P['gain']
 d=max(drift)+P['beta']*(P['K']//2)/32768+F(1,2*Q)
 trim=all(min(x,y,1-x,1-y,y-x/4)>2*d for z in P['bands']for x,y in z['ends'])
 # Hard promise: 15+1 comparison proof
 pr=(a['width']+c['width']/2+a['err']+c['err']+extra)/P['gain']
 return dict(ok=trim and r<G and guard<c['margin']and pr<G,step=b,
             guard=guard,radius=r,promise=pr,extra_raw=sigma,extra=extra)
def phi(x,a):return a*x/(1+(a-1)*x)
def loc(x,N):return F(round(N*x),N)
def sit(P,k,i,j,b):
 if not b:return address(P,i,j)
 r=j-i
 J=P['K']*i+P['shift']*r
 for h,z in enumerate(P['bands']):
  l=J-P['K']*z['I']
  if 0<=l<=P['K']*z['C']:
   x=move(nominal(P,h,l),P['beta']*F(r,32768),P['mu'])
   u,v=[loc(phi(loc(phi(p,1/d),2**b),d),Q)for p,d in zip(x,k)]
   assert 0<u<1 and 0<v<1 and 4*v>=u
   return u,v
 raise ValueError
def flip(x,P,k):
 D,B,*V=map(read,x['fields'])
 n=(floorcut(P,0,-P['Y'])+floorcut(P,0,P['Y'])+1)//2
 I=index(P,0,n)
 a=sit(P,k,*I,0);z=sit(P,k,*I,34)
 if a==z:return None
 def part(q):return val(B,*q)/val(D,*q),[val(v,*q)/val(D,*q)for v in V]
 b,t=part(a);bb,tt=part(z)
 low=P['bands'][0]['t']
 for corner in product(*[(-d,d)for d in x['width']]):
  F1,F2=dot(t,corner),dot(tt,corner)
  if F1+F2==0:continue
  mult=(2*low-b-bb)/(F1+F2)
  if abs(mult)>1 or round(b+mult*F1)==round(bb+mult*F2):continue
  src=[r*mult for r in corner];e=sum(src)
  def run(bits):
   def oracle(i,j):
    b,v=part(sit(P,k,i,j,bits))
    return [round(b+dot(v,src)),0,0]
   lab,path,short=probe(P,oracle)
   assert lab=='pass'and e<=0 or lab=='fail'and e>0 or lab=='review'and abs(e)<G
   return [lab,path]
  l,r=run(0),run(34)
  assert l[1][0][3]!=r[1][0][3]
  raw=[g+dot(src,m)for g,m in zip(x['center'],zip(*x['edges']))]
  # Also verify that knowing the old first response is not enough to translate it.
  same=[];pairs=[]
  for amount in (mult,F(-1),F(1)):
   row=[round(b+amount*F1),round(bb+amount*F2)]
   pairs.append(row)
   same.append([g+dot([amount*t for t in corner],m)for g,m in zip(x['center'],zip(*x['edges']))])
  assert len(set(map(tuple,pairs)))==3
  assert len(set(t[0] for t in pairs))==len(set(t[1]for t in pairs))==2
  return dict(first=I,physical=[a,z],raw_source=raw,three=same,first_reply_pairs=pairs,e=e,ideal=[b+mult*F1,bb+mult*F2],left=l,right=r)
 raise AssertionError('no witness')
def main():
 bank=[]
 for i,a in enumerate(get('Answers29.json')):
  x=convert(a['intrinsic'])
  if x['state']!='proved'or x['reg']==[[0,1],[1,1]]:continue
  k=[v for j,v in x['reg']];P=deepcopy(x['chart'])
  least=next(d for d in range(1,43)if bisect(P,k,d)['ok'])
  ans=bisect(P,k,34);assert ans['ok']
  P['guard']=ans['guard']
  example=flip(x,P,k)
  bank.append(dict(i=i,k=k,min_certified=least,claim=ans,flip=example))
  print(i,least,float(ans['radius']),None if not example else
        (example['first'],[float(z)for z in example['ideal']],example['left'][0],example['right'][0]))
 dump('Guard29.json',bank)
if __name__=='__main__':main()
