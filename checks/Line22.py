"""New analytic NURBS family. No external measurements. Irrational quantities
are compared by signs of rational numbers, with no rounded branch decisions."""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import json,csv
P=Path(__file__).resolve().parent
def norm2(v):return sum(x*x for x in v)
def csvout(f,rows):
 with (P/f).open('w',newline='',encoding='utf-8-sig')as fp:
  o=csv.DictWriter(fp,list(rows[0]));o.writeheader();o.writerows(rows)
def save(f,v):(P/f).write_text(json.dumps(v,ensure_ascii=False,indent=1,default=str)+'\n',encoding='utf8')
from functools import lru_cache
from itertools import combinations
Y=F(756000);H=F(1190*6000*5000,3969)
# index 0 already available. The fourth menu address is exactly on a trim boundary.
MENU=[(8192,256),(49152,16384),(49152,8192),(32768,12288)]
def field(i):
 v=F(MENU[i][1],65536);b=2*v*(1-v)
 return (0,b*(1-2*v)*Y,b*(1-b)*H),1-b
V,c=field(1);C2=norm2(V)
def below_sqrt(a,b):
 # a <= b*C with C>0
 if b<0:return a<0 and a*a>=b*b*C2
 return a<=0 or a*a<=b*b*C2
def floor_alg(a,b,d,e,scale,shift):
 # floor(scale*(a+b*C)/(d+e*C)+shift), positive denominator
 assert below_sqrt(-d,e) and (d or e)
 def le(r):
  q=(F(r)-shift)/scale
  return below_sqrt(q*d-a,b-q*e)
 l=-10**10*scale;u=-l
 assert le(l)and not le(u)
 while u>l+1:
  r=(l+u)//2
  if le(r):l=r
  else:u=r
 return l
@lru_cache(None)
def code(x,i,k):
 # x = E(s) in nm, so s=x/(C+c*x).
 # For x > 0 rational, the nonconstant endpoints are irrational:
 # flat encoding r*2**k+d equals floor(2**k*(y+1/2)) away from ties.
 assert isinstance(x,(int,F)) and x>=0
 if x==0:return actual(F(0),i,k)
 if i==4:
  # underlying weight 1-s in its decoded [63/64,1] slot. k=0 is free.
  return (floor_alg((c-64)*x,1,c*x,1,1<<k,F(0)),)
 z,t=field(i)
 return tuple((1<<k)//2 if not a else floor_alg(a*x,0,(c-t)*x,1,1<<k,F(1<<k,2)) for a in z)
def inverse(x):
 # rational enclosure to independently validate each algebraic itinerary
 n=10**50;l=isqrt(int(C2*n*n))
 return x/(F(l+1,n)+c*x),x/(F(l,n)+c*x)
def flat(y,k):
 n=1<<k;r=round(y)
 return n*r+min(n-1,(n*(y-r+F(1,2)))//1)
def actual(s,i,k):
 if i==4:return (min((1<<k)-1,((1<<k)*(1-64*s))//1),)
 v,t=field(i)
 return tuple(flat(z*s/(1-t*s),k) for z in v)
def price(i,k):
 # k=-1 means absent. The original coarse return at 0 is sunk.
 if k<0:return 0
 if i==4:return 0 if k==0 else 5+k
 return (0 if i==0 else 9)+3*k
def channel(x,i,k):
 r=code(x,i,k)
 for z in inverse(x):assert actual(z,i,k)==r
 return r
def actions(gamma):
 T=(5000-gamma,F(5000),5000+gamma)
 assert all(F(1,1000)<a<F(1,250)for x in T for a in inverse(x))
 assert code(T[0],0,0)==code(T[1],0,0)
 A=[]
 for i in range(5):
  prev=0
  for k in range(60):
   q=[channel(x,i,k)for x in T]
   # endpoint minus, exact threshold, endpoint plus
   mask=int(q[0]!=q[1])+2*int(q[1]!=q[2])
   assert prev&mask==prev
   if mask!=prev:
    A.append((price(i,k),i,k,mask,q))
   prev=mask
   if mask==3:break
  assert prev==3
 return A
def optimum(A,promise):
 req=2 if not promise else 1
 feasible=[]
 for n in range(1,1+req):
  for B in combinations(A,n):
   if len(set(a[1]for a in B))!=n:continue
   if not promise and not all(any(b[3]&h for b in B)for h in [1,2]):continue
   feasible.append((sum(b[0]for b in B),[(b[1],b[2])for b in B]))
 return min(feasible)if feasible else (None,[])
def dp(A,promise):
 # Collapse levels that produce no new partition of the endpoint scenarios.
 # After learning a prefix the same channel can be deepened at incremental cost.
 @lru_cache(None)
 def cost(P,levels):
  if len(P)<=1:return 0
  choices=[]
  for fee,i,k,_,q in A:
   if k<=levels[i]:continue
   buckets={}
   for t in P:buckets.setdefault(q[t],[]).append(t)
   if len(buckets)<2:continue
   hs=list(levels);hs[i]=k
   children=[cost(tuple(p),tuple(hs))for p in buckets.values()]
   if None not in children:choices.append(fee-price(i,levels[i])+max(children))
  return min(choices)if choices else None
 return cost((0,2)if promise else (0,1,2),(-1,-1,-1,-1,0))
def main():
 assert isqrt(C2.numerator)**2!=C2.numerator or isqrt(C2.denominator)**2!=C2.denominator
 for x,y in MENU:
  u,v=F(x,65536),F(y,65536)
  assert 0<=u<=1 and 0<=v<=F(1,4) and (u-F(1,2))**2+(v-F(1,8))**2>=F(1,256)
 # full tensor net, in nm after decoding B, weight code 1 at b4
 G=[]
 for i in range(5):
  for j in range(3):G.append([200*i,100*j,2*(50*(i%2)+1190*(j==1))])
 header=dict(knotsU=[0,0,0,'1/2','1/2',1,1,1],knotsV=[0,0,0,1,1,1],degree=[2,2],
   BCC_step_um=6,G=G,weight_code='1 at b4',D=0,original='rows 0 and 2 have weight 1-s; middle row is 1',
   interval=['1/1000','1/250'],outer=[0,1,0,'1/4'],hole=['1/2','1/8','1/16'],T_nm=5000,
   menu=MENU,H=code(F(5000),0,0),C_squared=C2,trigger_bracket=inverse(F(5000)))
 print('existing reply nm',header['H'],'C2',C2,'root approx',float(inverse(F(5000))[0]))
 rows=[];masks={}
 for g in [F(1),F(1,2),F(1,4),F(1,10),F(1,20),F(1,100),F(1,1000),F(1,10000),F(1,10**7)]:
  A=actions(g);masks[str(g)]=A
  for pledge in [True,False]:
   summary=[]
   for menu in ['original','new_only','mixed','weight_only','all']:
    B=[v for v in A if v[0]==0 or {'original':v[1]==0,'new_only':1<=v[1]<=3 and v[2]==0,'mixed':v[1]<4,'weight_only':v[1]==4,'all':True}[menu]]
    fee,plan=optimum(B,pledge);adaptive=dp(B,pledge)
    plan=[a for a in plan if a!=(0,0)]
    assert fee==adaptive
    rows.append(dict(gamma_nm=g,policy='promise' if pledge else 'review',interface=menu,
      fixed_price=fee,adaptive_price=adaptive,asks=str(plan),new_points=sum(1<=i<=3 for i,k in plan),
      suffix_bits=sum((1 if i==4 else 3)*k for i,k in plan),control_fields=sum(i==4 for i,k in plan)))
    summary.append(fee)
   print(g,'promise'if pledge else'review',summary)
 save('Line-22.json',dict(model=header,masks=masks))
 csvout('LineCosts-22.csv',rows)
if __name__=='__main__':main()
