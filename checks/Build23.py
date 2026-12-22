"""Rationalize numerical designs, certify continuous pass, synthesize invisible cubes.
All cases start with the actual five returns. No actual new replies are read."""
from Cases22 import *
from Finite22 import inverse
from Kernel22 import materialized
from functools import lru_cache
def seed(C,rec):
 Q,D=C.Q;M=C.M;t=F(M,10**7)
 h=[list(map(lambda x:F(str(x)),a))for r in rec['X']for a in r]
 w=[v*(1+t*c[0])for c,v in zip(h,D)]
 poles=[]
 for a,z in zip(h,w):
  poles.append([round(z*10**17/max(w))]+[round(d*M/(1+t*a[0])*10**9)for d in a[1:]])
 return poles
def unpack(C,poles):
 X=[[p+F(c,10**15)for p,c in zip(q,h[1:])]for q,h in zip(C.Q[0],poles)]
 W=[F(h[0],10**17)for h in poles];C.ok((X,W));return X,W
def cover(C,Z,cap):
 leaves=[];peak=F(0);limit=(cap/10**6)**2
 def branch(T,key):
  nonlocal peak
  assert len(key)<=61 and len(leaves)<1500
  a=0;b=1
  for r in T:
   for w,x,y,z in r:
    assert w>0
    u=x*x+y*y+z*z
    if u*b>a*w*w:a=u;b=w*w
  if F(a,b)<=limit:
   leaves.append(key);peak=max(peak,F(a*10**12,b));return
  ax=0 if len(key)in [9,33,41,47,49,51,53,55,57]else 1
  for i,H in enumerate(halves(T,ax)):branch(H,key+'uv'[ax]+str(i))
 for i,(_,T)in enumerate(C.g['charts']):branch(tensor(T,*Z,*C.Q),str(i))
 assert peak<=cap*cap
 return dict(upper_nm=root(peak,12,True),leaves=leaves)
def inner(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def evalrow(C,W,uv,K):
 u,v=uv
 U=rows(C.j['G'][3],[u*65536])[0];V=rows(C.j['G'][4],[v*65536])[0]
 w=sum(x*y*b for (x,y),b in zip(product(U,V),W))
 assert w>0
 f=[inner(V,k)/w for k in K]
 return [a*b for a,b in product(U,f)]
def right(C,Z,K,h):
 if h['lift']:
  L=h['lift']
  return [(F(i,65536),F(v))for i,v in L['loc']],[[round(F(str(x))*10**9)for x in r]for r in L['L']]
 u=[F(x,65536)for x in [1,4390,16384,32768,49152,61146,65535]]
 v=[F(str(round(x,6)))for x in h['proposal']['amps']]
 U=rows(C.j['G'][3],[t*65536 for t in u])
 V=rows(C.j['G'][4],[t*65536 for t in v])
 inv=inverse(U);dual=inverse([[inner(b,t)for t in K]for b in V])
 R=[]
 for i,k in product(range(7),range(2)):
  row=[]
  for r,s in product(range(7),range(2)):
   w=sum(x*y*b for (x,y),b in zip(product(U[r],V[s]),Z[1]))
   row.append(round(F(56,100)*inv[i][r]*dual[k][s]*w*10**9))
  R.append(row)
 return list(product(u,v)),R
def capacity(C,Z,K,L):
 X,W=Z;M=C.M;sides=[F(M*6,5)*s for s in [F(63,50),F(63,50),F(5000,3969)]]
 worst=0;cellgap=1
 for k,(p,q,w)in enumerate(zip(X,C.Q[0],W)):
  i,j=divmod(k,19)
  x=[abs(a-b)*10**6/s for a,b,s in zip(p,q,sides)]
  assert max(x)<F(1,2) and sum(x)<F(3,4)
  slack=min(F(1,2)-x[1],F(3,4)-sum(x))
  radius=sum(abs(a*K[0][j]+b*K[1][j])for a,b in zip(L[i*2],L[i*2+1]))/w/sides[1]
  assert radius<slack
  cellgap=min(cellgap,slack-radius,F(1,2)-x[0],F(1,2)-x[2])
  worst=max(worst,radius/slack)
 return worst,cellgap
def diagnostics(C,Z,K,L,pts,G):
 V=[];maxd=F(0);least=F(10**10)
 for i,q in enumerate(pts):
  assert all(0<t<1 for t in q)
  d=delta(C.g,Z,C.Q,[t*65536 for t in q]);b=evalrow(C,Z[1],q,K)
  coeff=[inner(b,h)for h in zip(*L)]
  h=abs(coeff[i])-sum(abs(t)for k,t in enumerate(coeff)if k!=i)
  assert h>0
  low=norm2(d)+2*abs(d[1])*h+h*h
  assert low>(C.M+G)**2
  least=min(least,F(root(low,12)))
  V.append(dict(uv=q,pass_at_nm=root(norm2(d),12),dominance_nm=root(h*h,12),
     necessary_cap_nm=root((((C.M+G)**2-norm2(d))/(2*abs(d[1])))**2,12,True),lower_nm=root(low,12)))
 return V,least
def main(app=None):
 if app:sys.path.insert(0,str(Path(app).resolve()))
 results=[];curves=[]
 cases={};bases={}
 for h in readj('Hints-23.json'):
  M=h['tau_nm'];G=F(h['gamma_nm'])
  if M not in cases:
   C=Case(META[int(M==50000)]);cases[M]=C;N,rs,J=kernels(C);bases[M]=[N[i]for i in rs]
  C=cases[M];K=bases[M]
  poles=seed(C,h['proposal']);Z=unpack(C,poles)
  if app:send(C.j,materialized(C,Z))
  cert=cover(C,Z,M-G)
  q,L9=right(C,Z,K,h);L=[[F(x,10**9)for x in r]for r in L9]
  r=len(q);ratio,cellgap=capacity(C,Z,K,L)
  V,least=diagnostics(C,Z,K,L,q,G)
  out=dict(tau_nm=M,id=C.h,gamma_nm=G,dimension=r,upper_nm=cert['upper_nm'],bad_lower_nm=least,
    peak_capacity_ppm_ceiling=-((-ratio*10**6)//1),cell_slack_ppb_floor=(cellgap*10**9)//1,
    leaves=len(cert['leaves']))
  print(out,flush=True);curves.append(out)
  results.append(dict(summary=out,poles=poles,H=C.H,L9=L9,witnesses=V,tree=cert['leaves']))
 save('Cubes-23.json',results);csvout('Centre-23.csv',curves)
if __name__=='__main__':main(*sys.argv[1:])
