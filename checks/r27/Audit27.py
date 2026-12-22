"""Independent of Atlas27, Probe27, Project27 or Bench27. Exact certificates for
the complete deployed templates and each saved short transcript."""
from Joint27 import *
from math import ceil
from itertools import product
from collections import Counter
import csv,gzip
if not __debug__:raise RuntimeError('assertions must be enabled')
def read(name):return json.loads((D/name).read_text())
def Bchart(key):
 P=plan(key);n=2**P['p'];Q=2**P['b'];guard=n//P['g']
 k=P['K'];pad=(k-1)//2;alpha=F(5,2*k)
 H=[(i,F(a))for i,a in P['knots']]
 assert H[0]==(0,0)and H[-1]==(n,1)and alpha==F(P['alpha'])and k==2*pad+1
 slope=[]
 for (i,a),(j,b)in zip(H,H[1:]):
  assert i<j and a<b
  slope.append(n*(b-a)/(j-i))
 assert (2-alpha)/(alpha*min(slope))<=F(P['inverse'])
 assert max(max(slope),P['g']+(1-alpha)*max(slope))<=F(P['forward'])
 a=[]
 for s,b in enumerate(P['bands']):
  L,R=map(F,[b['l'],b['r']]);c=b['C'];z=F(b['t'])
  assert 0<L<R<1 and z.denominator==2 and z>0 and L+R==2*z/5
  first=P['first_column'][s];delta=(R-L)/(c-1)
  assert H[1+2*s]==(first-pad,L-delta*pad)and H[2+2*s]==(first+c-1+pad,R+delta*pad)
  assert first-pad>=guard and first+c-1+pad<=n-guard
  r=alpha*delta*pad
  assert L-r-F(1,2*Q)>(R+F(1,2*Q))/4 and R+r+F(1,2*Q)<1
  den=min(2*L*(1-L),2*R*(1-R))
  assert den>0
  assert F(b['cap'])>=F(1,100)
  assert F(b['cap'])<=min((z-5*L+2*r)/(2*L*(1-L)),(5*R-z+2*r)/(2*R*(1-R)))
  eps=((F(1,10)+R/100)*r+F(262,100*Q))/den
  m=max(z-5*L,5*R-z)/den+2*r/den
  assert F(5,k)>2*m
  gap=(F(5,k)+2*m)*delta/den
  assert eps==F(b['err']) and gap==F(b['gap']) and b['slots']==c*k
  a.append((L,R,eps,gap))
 a0,a1,e0,h0=a[0];b0,b1,e1,h1=a[1]
 gap=F(1,2)/(1-b0)-F(1,2)/(1-a1)
 buf=F(P['guard'])
 assert gap>0 and buf>e0+e1 and F(P['bands'][1]['cap'])>=F(1,100)+buf
 assert (h0+h1+buf+e0+e1)/gap==F(P['bound'])<g
 assert P['budget']==P['bands'][0]['slots'].bit_length()+2
 print('PASS template',key,'radius',float(F(P['bound'])),'L',float(F(P['forward'])),'inverse',float(F(P['inverse'])))
def check():
 A=read('R27_mixed.json');B=read('R27_single.json')
 XX=read('Truth-27.json')
 assert XX['A']==[[d['x'],d['y']]for d in A['cases']]and XX['B']==[d['source']for d in B['cases']]
 logs=json.loads(gzip.decompress((D/'History-27.json.gz').read_bytes()))
 cnt=Counter();ans=[];qsum=0
 for z in logs:
  k=z['plan'];s=z['group'];i=z['case']
  C=list(map(F,XX[s][i]));truth=dot(C,C)if k=='A'else dot(C,[1,2,1])
  assert (k!='A'and all(l<=v<=h for v,l,h in zip(C,[F(29,10),F(-1,100),F(19,10)],[F(31,10),F(1,100),F(21,10)])))or (k=='A'and all(3<=x<=4 for x in C))
  assert len(z['log'])==z['points'] and z['points']<=(28 if k=='A'else plan(k)['budget'])
  for _,u,v,y in z['log']:
   w=[round(dot(q,C))for q in forms(k,u,v)]
   assert y==[w[0],0,w[1]if len(w)>1 else 0]
  qsum+=len(z['log'])
  for t in z['packet']:assert t in [u[1:]for u in z['log']]
  r=bounds(k,z['packet'])
  assert z['decision']in signs(k,r) and r[0]<=truth<=r[1]
  smallest=None
  for t in range(1,1+len(z['packet'])):
   if any(z['decision']in signs(k,bounds(k,list(sub)))for sub in combinations(z['packet'],t)):
    smallest=t;break
  assert smallest
  cnt[s,k,smallest]+=1
  ans.append([s,k,i,z['decision'],len(z['packet']),smallest,*r])
 with (D/'Intervals-27.csv').open('w',newline='',encoding='utf8')as f:
  fcsv=csv.writer(f);fcsv.writerow(['source_group','plan','index','sign','saved','shortest_closed_subset','lower_E2_A_E_B','upper_E2_A_E_B','B_x_range']);fcsv.writerows(ans)
 print('PASS',len(logs),'histories',qsum,'complete paid replies; same sign via closed-subset LP',sorted(cnt.items()))
if __name__=='__main__':
 for k in read('Plans-27.json')['plans']:Bchart(k)
 check()
