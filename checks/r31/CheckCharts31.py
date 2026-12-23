"""Verify compiled plans from the wire format using exact geometry and bin endpoint tests.
Depends only on the independent arithmetic of Integer31 (not the search).
"""
from Integer31 import *
from collections import Counter
import csv
H=F(1,2);A=F(1);O=F(0)
U=100000
def tri_area(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def tris(slot):
 square=[(O,O),(A,O),(A,A),(O,A)]
 if slot==4:return square,(H,H)
 if slot<=3:
  s,h=square[slot],square[(slot+1)%4]
  return [s,h,(H,H)],[(H,H/2),(H+H/2,H),(H,H+H/2),(H/2,H)][slot]
 assert slot in [5,6]
 a=H*(slot-5)
 return [(a,O),(a+H,O),(a+H,A),(a,A)],(a+H/2,H)
def matrix_norm(a,b):
 t=tri_area(*a)
 assert t>0
 G=[((a[(j+1)%3][1]-a[(j-1)%3][1])/t,(a[(j-1)%3][0]-a[(j+1)%3][0])/t)for j in range(3)]
 return max(sum(abs(sum(pt*r for pt,r in zip(coord,col)))for col in zip(*G))for coord in zip(*b))
def geocheck(Z,g,key):
 i=int(key[0])
 # Check the physical point, not the pre-rounded one.
 x,y=map(q,g['xy']);a=int(x>1);x-=a
 assert a==g['side']
 zone,P=tris(g['slot']);T=(x,y)
 assert P==tuple(map(q,g['dial']))
 norm=O
 for t,u in zip(zone,zone[1:]+zone[:1]):
  A0=[t,u,P];A1=[t,u,T]
  norm=max(norm,matrix_norm(A0,A1),matrix_norm(A1,A0))
 assert norm==q(g['stretch'])and norm<=16
 c=q(g['safe_radius_um'])
 assert c>=q(Z['reserve'])+q(Z['rho'])
 n=lcm(x.denominator,y.denominator,U,q(Z['radius']).denominator,80)
 args=(n,1,0,int(c*n/U),int(q(Z['radius'])*n))
 assert eligible(int((x+a)*n),int(y*n),args,(0,1))
 rho=q(Z['rho'])/U
 # Bernstein range here factors as two axial quadratics; include any internal stationary point.
 rows=[]
 for v in (x,y):rows.append([v-rho,v+rho]+([H]if abs(v-H)<=rho else []))
 B=[4*p*(1-p)*r*(1-r)for p,r in product(*rows)]
 assert min(B)>0 and [min(B),max(B)]==list(map(q,g['B']))
 K=K0(Z)[a];eta=q(Z['eta']);w,u=ends(Z,key)
 def f(b,t):return K*t*b/(1-b+t*b)
 l=f(max(B),w)+eta;r=f(min(B),u)-eta
 assert [l,r]==[q(g['left']),q(g['right'])]
 t=g['cut'];v=t+H
 assert l<v or l==v and t%2==0
 assert r>v or r==v and (key.endswith('lo')or t%2==1)
 assert min(v-l,r-v)==q(g['slack'])
def check(Z,p):
 b=p['b'];stream=p['bits'];k=0
 def take(n):
  nonlocal k
  assert k+n<=len(stream)
  a=int(stream[k:k+n],2);k+=n;return a
 assert take(3)==1 and take(4)==b and take(1)+1==p['p'] and take(1)==int(Z['contract']=='review')
 j=take(3);n=2**j;code=take(1);x,y=F(take(j),n),F(take(j),n)
 assert [x,y]==list(map(q,p['J']['xy']))and code==p['J']['centered_code']
 d=F(p['J']['safe_radius_um'],U)
 assert d*U>=q(Z['rho'])+q(Z['reserve'])and d<min(x,1-x,y-F(3,16),1-y)
 for c,keep in [(H,code),(F(3,8),1-code)]:
  if keep:assert sum(max(0,abs(t)-d)**2 for t in [x-c,y-H])>q(Z['radius'])**2
  else:assert max((x-c+s*d)**2+(y-H+t*d)**2 for s,t in product((-1,1),repeat=2))<q(Z['radius'])**2
 keys=sorted(str(i)+j for i in (0,1)for j in (('lo','hi')if Z['contract']=='review'else ('hard',)))
 assert sorted(p['ask'])==keys
 slots=[[],[]]
 for key in keys:
  g=p['ask'][key];h=take(1);s=take(3);v=take(4)
  assert (h,s,v)==(g['side'],g['slot'],g['cut'])
  q1,q2=F(take(b),2**b)+h,F(take(b),2**b)
  assert [q1,q2]==list(map(q,g['xy']))
  assert all((q(t)*2**p['p']).denominator==1 for t in g['dial'])
  geocheck(Z,g,key);slots[h].append(s)
 for S in slots:
  assert len(S)==len(set(S))and (set(S)<=set(range(4))or set(S)<={4}or set(S)<={5,6})
 assert k==len(stream)
 # The no-two-cuts assumption for the price lower bound applies only on this interval.
 a,t,b=weights(Z,1);c,h,d=weights(Z,0)
 assert a<t<b<c<h<d
 assert max(K0(Z))*F(3,16)*F(20,19)**2*(d-a)<1
def main():
 rows=[];count=0
 for group,plan in [('Dev','DevChart31.json'),('Public','NewChart31.json')]:
  for i,(Z,catalogue)in enumerate(zip(load(group+'31.json'),load(plan),strict=True)):
   for p in catalogue:
    check(Z,p);count+=1
    j=2*p['J']['p']+1;cost=1+2*p['p']+4
    rows.append([group,i,p['b'],p['p'],Z['contract'],p['n']//2+1,p['n']+1,
         len(p['bits']),j+cost*(p['n']//2),j+cost*p['n'],1+4*(p['n']//2),
         float(q(p['stretch'])),p['safe_radius_um'],float(q(p['slack'])*1000)])
 with (D/'Prices31.csv').open('w',encoding='utf8',newline='')as f:
  a=csv.writer(f);a.writerow('pool id b p contract adaptive fixed header explicit_adaptive explicit_fixed sync_adaptive stretch Zclear_um reserve_read_nm'.split());a.writerows(rows)
 print('PASS',count,'charts and serialized thresholds.')
if __name__=='__main__':main()
