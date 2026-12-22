from Check21 import *
from fractions import Fraction as F
import csv,sys,re
def null(h,D,U,X):
 j=U['jobs'][h];a=Audit(j,U['geo'][j['geom']]);results=[]
 for key,cert in D.items():
  if not cert:continue
  name,k=key.split('_');d=X[h][name];r=d[k]
  prefix=d['prefix']+([[d['i'],d['received']]]if k=='after'else [])
  A=r['anchor'];z=r['rays'][cert['index']]
  w=z['end'][0].copy()
  for i,num,den in cert['repair']:w[i]=F(int(num,16),int(den,16))
  B=w,A[1];a.enc(A,prefix);a.enc(B,prefix)
  maxcount=0
  for i,y in prefix:
   p=a.at(A,i);q=a.at(B,i)
   assert all(t*q[3]==v*p[3]for t,v in zip(p,q))
   V,Y,R=a.co(i);s=a.t*a.j['unit'];s0=1000<<36
   count=[0,0,0]
   for c,d0,x,y,z0 in R:
    if w[c]==A[0][c]:continue
    for l,raw in enumerate([x,y,z0]):
     # P_c equals the common ideal point only when this contribution is zero.
     if ((raw*V-Y[l])*s0+V*A[1][c][l]*s)*p[3]!=p[l]*V*s*(1<<36):count[l]+=1
   maxcount=max(maxcount,max(count))
  assert maxcount>1 and maxcount==cert['contributions']
  q=a.at(B,z['k']);assert large(q)
  v=sum(x*x for x in q[:3])*(a.t*1000)**2/q[-1]**2
  assert isqrt(int(v))==cert['nm']and a.a[z['k']]==cert['address']
  results.append([a.t,name,k,len(prefix),cert['changed'],maxcount,*cert['address'],cert['nm']])
 return results
def fee(tag,v):
 s=json.dumps([tag,*v],separators=(',',':'))+'\n'
 return len(re.findall('[QE]|[0-9]|[^0-9QE]+',s))
def main():
 check_files()
 U=read('Public-20');L=read('Ledger-21')['jobs'];E=read('Evidence-21');X=read('Extra-21')
 certified={h for h,z in E.items()for f in z if not f['prefix']and f.get('rays')}
 assert certified==set(X)|{h for h,r in L.items()if r['B']['steps']}and len(certified)==59
 results=[v for h,D in read('ExactNull-21').items()for v in null(h,D,U,X)]
 with (P/'NullSummary-21.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.writer(f);w.writerow('tau,plan,stage,measured,changes,terms,u,v,over_lower_nm'.split(','));w.writerows(results)
 I=read('Invoice-20');N=0
 for s in csv.DictReader((P/'Bills-21.csv').open(encoding='utf-8-sig')):
  plan=s['plan'];budget=int(s['budget'])
  tot=I['header'];n=0
  for h,r in L.items():
   p=r[plan];A=p['steps'][:budget];n+=len(A)
   for t in A:tot+=fee('Q',t['a'])+fee('E',t['y'])
   status=A[-1]['proof']['status']if A else p['initial']['status']
   if status=='open':tot+=I['jobs'][h]['fallback' if budget else 'push']
  assert tot==int(s['extra']) and n==int(s['reads']) and tot+I['common']==int(s['total']);N+=1
 print('PASS',len(results),'exact repaired pairs,',len(certified),'static obstructions,',N,'bills')
if __name__=='__main__':main()
