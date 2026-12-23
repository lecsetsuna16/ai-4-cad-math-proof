"""Offline service. Actual parameters and error patterns stay here. No access by search."""
from Wire33 import *
from collections import Counter
import csv
def reproduce(d,N,packet,eta,s,u,v,mode):
 history=[];path=[]
 for j in range(4):
  a=reply(packet,history)
  if 'next'not in a:break
  x,y=a['registered'];assert safe(d,(x,y))
  X=x+(-1)**j*F(d['rho_um'],100000)*mode[0]
  Y=y+F(d['rho_um'],100000)*mode[1]
  h=surface(N,(X,Y),s,u,v);bias=eta*mode[2]*(-1)**j
  assert h==eval0(site(d,X,Y),s,u,v)
  k=rn(h+bias);history.append(k);path.append(dict(address=a,landing=[X,Y],height=h,error=bias,k=k))
 else:raise ValueError('too many queries')
 assert a['result']==('pass'if s<0 else'reject')
 return dict(s=s,u=u,v=v,E=5+s,steps=path,decision=a['result'])
def main():
 d=read('Dev33.json')[0];N=read('Shell33.json')[0]
 P=json.loads(Path('Packet33.json').read_text(encoding='utf8'))
 out=[];C=Counter()
 for i,e in enumerate([d['eta_um'],F(257,1000)]):
  for s,u,v,mode in product([-d['s_limit'],-d['gamma'],d['gamma'],d['s_limit']],
         [-d['nuisance'],Z,d['nuisance']],[-d['nuisance'],Z,d['nuisance']],[(1,1,-1),(0,0,0),(-1,1,1)]):
   a=reproduce(d,N,P[i],e,s,u,v,mode)
   k=(i,len(a['steps']),a['decision'])
   C[k]+=1
   if C[k]==1 or mode==(0,0,0)and v==u==0:out.append(dict(arm=i,**a))
 print('PASS raw paths',dict(C))
 write('Trace33.json',dict(counts=[list(k)+[v]for k,v in C.items()],examples=out))
 # Two concrete conflicts for strict review on the chosen 50 nm point set.
 Q=read('Choice33.json')[0][-1]['plan'][:3]
 extra=[]
 for a,b in [((-d['gamma'],F(3,10),-F(2,5)),(F(1,100),Z,-H)),((Z,Z,Z),(d['gamma'],Z,Z))]:
  u,v=[[rn(surface(N,p,*src))for p in Q]for src in (a,b)]
  assert u==v
  extra.append(dict(sources=[a,b],code=u))
 write('Review33.json',extra)
 # Same priced signed payload for the direct list and the charts.
 with open('Cost33.csv','w',newline='',encoding='utf8')as f:
  W=csv.writer(f)
  W.writerow('case nsites posts batches header_bits rule_bits list_bits full_explicit chart_explicit cache_index synced'.split())
  for i,name,m,b in [(0,'nominal',3,1),(1,'wide_fixed',4,1),(1,'wide_tree',3,2)]:
   n=len(sites(P[i]['header']))
   W.writerow([name,n,m,b,len(P[i]['header']),len(P[i]['rule']),3+n*8,12*m,8*m,6*m,4*m])
if __name__=='__main__':main()
