"""Independent scalar regression. No old solver or external inputs. micrometres."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
def rn(a,b):
 k,r=divmod(a,b)
 return k+int(2*r>b or 2*r==b and k%2)
def peak(i,v):
 return min(v*(1-m)/(m*(k-v)) for m,k in [(F([49,60][i],256),24),(F(1,4),20)])
def levels(i):return [peak(i,F(r,1000)) for r in (4999,5000,5001)]
def extrema(a,b,n,d):
 # a,b are local numerators, positional error d in um
 p=100000*n
 def rv(x):
  h=abs(100000*x-p//2)
  return (p//2)**2-(h+n*d)**2,(p//2)**2-max(h-n*d,0)**2
 return [4*x*y for x,y in zip(rv(a),rv(b))],p**4
def f(w,K,N,D):
 a,b=w.as_integer_ratio()
 return F(K*a*N,b*D+(a-b)*N)
def scan():
 n=128;close=[]
 l,c,h=levels(0)
 assert [l,c,h]==[F(14997,15001),1,F(15003,14999)]
 for i,k in enumerate([24,20]):
  for x,y in product(range(1,n),repeat=2):
   (lo,hi),d=extrema(x,y,n,1)
   def ends(w,N,t):
    a,b=w.as_integer_ratio();v=b*d+(a-b)*N
    return rn(k*a*N*10000+t*v,v*10000)
   if ends(l,hi,3)<ends(h,lo,-3):
    close.append([i,x,y])
    assert i==0 and (x-64)**2+(y-64)**2==32**2
 assert len(close)==4
 return close
def check(i,gate,b,X,Y,j,rho,eta):
 n=2**b;side=X//n;qx=X%n
 x=F(X,n);y=F(Y,n);r=(1000+rho)/100000
 assert min(x,2-x,y,1-y,abs(x-1))>r and (x+r<F(7,4) or y+r<F(3,4))
 assert x-r>F(3,16) or y-r>F(3,16)
 assert all(max(0,abs(x-c)-r)**2+max(0,abs(y-F(1,2))-r)**2>F(1,16) for c in (F(3,8),F(1,2)))
 (lo,hi),D=extrema(qx,Y,n,rho)
 u,t,v=levels(i)
 a,b={'lo':(u,t),'hi':(t,v),'hard':(u,v)}[gate];K=[24,20][side]
 cut=j+F(1,2)
 return min(cut-f(a,K,hi,D),f(b,K,lo,D)-cut)*1000-eta
def main():
 raw=scan();report=[]
 for cfg in [[(0,'hard',7,93,31,3),(1,'hard',7,163,60,3)],
             [(0,'hard',8,355,99,4),(1,'hard',8,437,101,3)],
             [(0,'hi',9,768,175,4),(0,'lo',9,701,209,4),(1,'hi',9,884,240,3),(1,'lo',9,745,371,3)]]:
  slack=lambda r,e:min(check(*q,r,e)for q in cfg)
  L,H=0,10000
  while H>L+1:
   a=(L+H)//2
   if slack(F(a,1000),F(1,5))>0:L=a
   else:H=a
  assert slack(F(L,1000),F(1,5))>0>=slack(F(H,1000),F(1,5))
  row=dict(plan=cfg,rho_um=F(L,1000),extra_nm=slack(1,F(1,5)),at_03=slack(1,F(3,10)))
  print(row['rho_um'],float(row['extra_nm']),float(row['at_03']))
  report.append(row)
 assert report[1]['at_03']>F(237,1000)
 assert [r['rho_um']*1000 for r in report]==[1161,4251,1141]
 print('PASS raw',raw)
 Path('Precision32.json').write_text(json.dumps(dict(raw=raw,probe=report),default=str,indent=1),encoding='utf8')
if __name__=='__main__':main()
