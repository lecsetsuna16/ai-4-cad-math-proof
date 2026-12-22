"""Fixed-address alphabets and offline test harness. All oracle calls charged on first use."""
from Receiver25 import *
from math import comb,gcd,ceil,floor
import csv
P=Path(__file__).resolve().parent
G=F(1,10**7)
L,H=F(5,8),F(5,6)
def isilver(p):
 n=2**p
 a,q=0,1
 while 4*(a+2*q)<=n:a,q=q,a+2*q
 assert q<=n//4 and 12*q>n and abs((a+q)**2-2*q*q)==1 and abs(alpha-F(a,q))<F(1,q*q)
 return a,q
def power_cap(d,n):
 l,h=0,n
 while l+1<h:
  j=(l+h)//2
  if j**d>=8*n**(d-1):h=j
  else:l=j
 return h,max(F(1),F(h**d-(h-1)**d,2))/(9*n**d)
def oddroot(z,p):
 # z = 1 mod 8. Lift an odd square root to modulus 2N.
 n=2**p
 assert 8<=n and z%8==1
 b=1
 for k in range(3,p+1):
  assert (b*b-z)%(1<<k)==0
  if (b*b-z)%(2<<k):b+=1<<(k-1)
 b=min(b%n,(-b)%n)
 assert 0<2*b<n and (b*b-z)%(2*n)==0
 return b
def square_node(p,k):
 n=1<<p;z=32*k+4
 j=2*oddroot(z//4,p)
 assert (z-j*j)%(8*n)==0
 i=(z-j*j)//(8*n)
 assert 0<i<n and 0<j<n
 return i,j
def near(kind,p,t):
 n=2**p
 if kind=='axis' or kind.endswith('mix'):
  i=round(t*n)
  return i,(n-1 if kind=='mesh_mix'else n//2)
 if kind=='rational':
  a,q=5741,13860
  assert n>=4*q and gcd(a,q)==1
  z=round((q+a)*n*t)
  j=n//2+((z*pow(a,-1,q)-n//2)%q)
  i=(z-a*j)//q
  assert q*i+a*j==z
  return i,j
 if kind=='silver':
  a,q=isilver(p)
  z=round(q*((1+alpha)*n*t-alpha*(n//2)))
  k=(z*pow(a,-1,q))%q
  return (z-a*k)//q,n//2+k
 if kind=='pow2':
  return square_node(p,round((9*n*n*t-4)/32))
 d=int(kind[3:])
 i=floor(9*n*t/8);l,r=0,power_cap(d,n)[0]
 def f(j):return field(kind,F(i,n),F(j,n))
 while l+1<r:
  j=(l+r)//2
  if f(j)<t:l=j
  else:r=j
 return i,min([max(1,l),r],key=lambda j:abs(f(j)-t))
def radius(kind,p):
 n=1<<p
 if kind=='rational':return F(1,2*19601*n)
 if kind=='silver':return F(15,14*n*isilver(p)[1])
 if kind=='pow2':return F(16,9*n*n)
 if kind.startswith('pow'):return power_cap(int(kind[3:]),n)[1]
 return F(1,2*n)
def collect(kind,p,b,oracle,early=False,mode='review',gamma=G):
 n=2**p;R={};rounds=0
 def call(i,j):
  assert 0<i<n and 0<j<n
  if (i,j)not in R:R[i,j]=oracle(i,j)
  return R[i,j]
 def data():return [[i,j,v]for (i,j),v in R.items()]
 if kind in ('pow2','rechart'):
  # Binary search on the ordered cut indices, with two sentinels.
  lo=ceil((9*n*n*L-4)/32)-1;hi=floor((9*n*n*H-4)/32)+1
  assert hi-lo<=1<<b
  sub=[[lo,hi],[lo,hi]]
  while max(y-x for x,y in sub)>1:
   rounds+=1
   for r,I in zip([0,2],sub):
    if I[1]-I[0]<=1:continue
    m=sum(I)//2;i,j=square_node(p,m)
    I[int(call(i,j)[r]>=3)]=m
   if early and receive(kind,p,data(),mode,gamma)['label']in ('pass','fail','review'):break
 else:
  mixed=kind.endswith('mix');l,h=(F(3,20),F(3,4))if mixed else(L,H)
  sub=[[l,h],[l,h]]
  for _ in range(b):
   rounds+=1
   for r,I in zip([0,2],sub):
    t=sum(I)/2;i,j=near(kind,p,t)
    s=F(i,n)if mixed else field(kind,F(i,n),F(j,n))
    assert abs(s-t)<=radius(kind,p)
    cut=1 if mixed and r==0 else 3
    if call(i,j)[r]>=cut:I[1]=min(I[1],s)
    else:I[0]=max(I[0],s)
    assert I[0]<=I[1]
   if early and receive(kind,p,data(),mode,gamma)['label']in ('pass','fail','review'):break
 return data(),rounds
def bank():
 cases=[(F(3),F(3)),(F(4),F(4)),(F(3),F(4)),(F(4),F(3)),
        (F(3476321511798,10**12),F(3593770685034,10**12)),(F(3476321767708,10**12),F(3593770718529,10**12)),
        (F(33,10),F(18781639305449,5000000000000)),(F(8250001,2500000),F(18781639305449,5000000000000))]
 for i in range(7):
  x=F(32+i,10)
  for t in (5-G,5+G,5-2*G,5+2*G):
   y=isqrt(int((t*t-x*x)*10**28))
   cases.append((x,F(y+int(t>5),10**14)))
 return cases
def main():
 logs=[];truth=[];rows=[]
 for kind,p,b in [('rational',16,26),('silver',16,26),('pow2',14,24),('pow6',16,26),('mesh_mix',32,32),('patch_mix',32,32)]:
  n=1<<p
  for i,(x,y)in enumerate(bank()):
   assert 3<=x<=4 and 3<=y<=4
   obs,d=collect(kind,p,b,lambda u,v:reply(kind,n,u,v,x,y))
   z=receive(kind,p,obs,'review',G)
   assert z['label']in ('pass','fail','review')
   val=x*x+y*y
   assert (z['label']=='pass' and val<=25)or(z['label']=='fail' and val>25)or(z['label']=='review'and(5-G)**2<val<(5+G)**2)
   if val<=(5-G)**2 or val>=(5+G)**2:
    q=receive(kind,p,obs,'promise',G)
    assert q['label']==('pass' if val<=25 else 'fail')
   logs.append(dict(kind=kind,p=p,mode='review',gamma=str(G),records=obs))
   truth.append([str(x),str(y)])
   # The first and last cuts per component in the completed order suffice.
   cut=[]
   for r in (0,2):
    t=1 if r==0 and kind.endswith('mix')else 3
    for yes in (True,False):
     u=[a for a in obs if (a[2][r]>=t)==yes]
     proj=lambda a:F(a[0],n)if kind.endswith('mix')else field(kind,F(a[0],n),F(a[1],n))
     if u:
      h=(min if yes else max)(u,key=proj)
      if h not in cut:cut.append(h)
   zz=receive(kind,p,cut,'review',G)
   assert zz['label']in ('pass','fail','review')and len(cut)<=4
   rows.append([kind,p,i,len(obs),d,z['label'],len(cut),zz['label']])
  print('PASS',kind,p,b,len(bank()),'histories',flush=True)
 for k,z in [('Questions',logs),('Truth',truth)]:
  (P/(k+'-25.json')).write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
 with (P/'Synthetic-25.csv').open('w',encoding='utf-8-sig',newline='')as f:
  out=csv.writer(f);out.writerow(['kind','p','case','points','rounds','review_contract','extreme_subset','subset_label']);out.writerows(rows)
if __name__=='__main__':main()
