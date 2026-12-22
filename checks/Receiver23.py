"""Receiver using only the public representation, certified constants, free exact
weight/point data and the chosen reports. Supply valid, authenticated histories.
The optional numerical certificate routine can return inconclusive."""
from Check21 import read,axis
from fractions import Fraction as F
from itertools import product
from math import isqrt,lcm,comb
from pathlib import Path
import json
P=Path(__file__).parent
def get(name):return json.loads((P/name).read_text(encoding='utf8'))
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def multiply(A,B):return [[dot(r,c)for c in zip(*B)]for r in A]
def solve(A,B):
 n=len(A);T=[list(x)+list(y)for x,y in zip(A,B)]
 for i in range(n):
  t=next(j for j in range(i,n)if T[j][i]);T[i],T[t]=T[t],T[i]
  p=T[i][i];T[i]=[x/p for x in T[i]]
  for k in range(n):
   if k==i or not T[k][i]:continue
   a=T[k][i];T[k]=[x-a*y for x,y in zip(T[k],T[i])]
 return [v[n:] for v in T]
def iv(A):return solve(A,[[F(i==j)for j in range(len(A))]for i in range(len(A))])
def row(j,a,b):return [axis(j['G'][a],b)[i]for i in range(j['G'][a][1])]
def mat(j,s,t):
 out=axis(j['G'][3],s);v=axis(j['G'][4],t)
 return [out[i]*v[k] for i in range(7)for k in range(19)]
def nominal(j):
 Q=[[F(k,j['unit'])for k in q]for q in j['X']]
 D=[F(k,j['wscale'])for _,k,_ in j['w']]
 return Q,D
def record_map(Q,D,W,f):
 r0=[s*t for s,t in zip(f,D)];r1=[s*t for s,t in zip(f,W)]
 d0=sum(r0);d1=sum(r1);assert d0>0 and d1>0
 return d1,[10**6*(dot(r1,p)-d1*dot(r0,p)/d0)for p in zip(*Q)]
def samples(j,W,X,pts):
 # Forward protocol for independently generated mathematical examples.
 Q,D=nominal(j)
 Y=[[10**6*w*(a-b)for a,b in zip(x,q)]for x,q,w in zip(X,Q,W)]
 out=[]
 for s,t in pts:
  f=mat(j,s,t);c,r=record_map(Q,D,W,f)
  out.append([(a+dot(f,y))/c for a,y in zip(r,zip(*Y))])
 return out
def reconstruct(j,g,W,old,obs,cols):
 Q,D=nominal(j)
 def lift(u,v,r):
  d,z=record_map(Q,D,W,mat(j,u,v))
  return [d*F(x)-y for x,y in zip(r,z)]
 oldmap={tuple(q):r for q,r in zip(g['addresses'],old,strict=True)}
 X=sorted({u for u,v in oldmap})[::2][:7];Y=sorted({v for u,v in oldmap})
 U=iv([row(j,3,i)for i in X])
 V=iv([row(j,4,i)for i in Y]+[[F(i==k)for i in range(19)]for k in [7,13]])
 F0=[[lift(x,y,oldmap[x,y])for y in Y]for x in X]
 B=multiply(U,[[z for p in r for z in p]for r in F0])
 Z=[]
 for x in B:Z.extend(multiply(V,[x[i:i+3] for i in range(0,51,3)]+[[F(0)]*3]*2))
 if not obs:
  return [[a+y/(10**6*w) for a,y in zip(q,r)] for q,r,w in zip(Q,Z,W)]
 K=[v[-2:]for v in V]
 A=[];b=[]
 for s,t,r in obs:
  u,v=row(j,3,s),row(j,4,t)
  y=lift(s,t,r)
  A.append([a*dot(v,c) for a in u for c in zip(*K)])
  f=mat(j,s,t)
  b.append([a-dot(f,c) for a,c in zip(y,zip(*Z))])
 for col in cols:
  A.append([x*int(i==3) for i in range(7)for x in K[col]])
  b.append([-x for x in Z[57+col]])
 assert len(A)==14
 L=solve(A,b)
 poles=[]
 for i in range(7):
  for c,d in enumerate(multiply(K,L[2*i:2*i+2])):
   k=i*19+c
   poles.append([y+(p+q)/(10**6*W[k])for y,p,q in zip(Q[k],Z[k],d)])
 return poles
# Shared exact product construction and split kernel from Opposite20 and Cases22.
def tensor(T,X,w,Q,d):
 def mat(A,W):
  H=[[v]+[t*v for t in p]for p,v in zip(A,W)]
  k=lcm(*(u.denominator for r in H for u in r))
  return [[int(k*u)for u in r]for r in H]
 def combine(t,M):return [sum(k*M[i][s]for i,k in t)for s in range(4)]
 E=mat(X,w);B=mat(Q,d)
 m=len(T)-1;n=len(T[0])-1
 A=[(i,j,combine(t,E),combine(t,B))for i,line in enumerate(T)for j,t in enumerate(line)]
 R=[[[0,0,0,0]for i in range(2*n+1)]for j in range(2*m+1)]
 for i,j,e,_ in A:
  for p,l,_,b in A:
   r=R[p+i][j+l];r[0]+=e[0]*b[0]
   for t in [1,2,3]:r[t]+=e[t]*b[0]-b[t]*e[0]
 D=lcm(*(comb(2*m,k)for k in range(2*m+1)))*lcm(*(comb(2*n,k)for k in range(2*n+1)))
 return [[[x*(D//(comb(2*m,i)*comb(2*n,j)))for x in r]for j,r in enumerate(line)]for i,line in enumerate(R)]

def halves(T,axis):
 # de Casteljau half subdivision on the full product, not a sampled maximum.
 if axis:T=list(zip(*T))
 n=len(T)-1
 L=[];R=[];q=T
 for k in range(n,-1,-1):
  L.append([[x<<k for x in c]for c in q[0]])
  R.append([[x<<k for x in c]for c in q[-1]])
  q=[[[u+v for u,v in zip(a,b)]for a,b in zip(x,y)]for x,y in zip(q,q[1:])]
 R.reverse()
 if axis:return list(zip(*L)),list(zip(*R))
 return L,R

def classify(j,g,W,X,cap):
 # Separate a finite-precision certificate from the theoretical information bound.
 # Round reconstructed poles to 10^-6 nm; the vector error is <10^-6 nm.
 A=[[F(round(x*10**12),10**12)for x in r]for r in X]
 error=F(1,10**6)
 v0=cap-error;v1=cap+error
 cells=0;peak=F(0);corner=F(0);witness=None
 def scout(T,box):
  # No query. Search the reconstructed polynomial on the public u interpolation
  # lines. Floats only nominate a counterexample, checked as a rational point.
  m=len(T)-1;n=len(T[0])-1
  for raw in (1,65535,32768,16384,49152,4390,61146):
   u=F(raw,65536);a=[raw**i*(65536-raw)**(m-i)*comb(m,i)for i in range(m+1)]
   B=[[dot(a,f)for f in zip(*row)]for row in zip(*T)]
   z=max(k[0]for k in B)
   H=[[float(F(t,z))*comb(n,i)for t in row]for i,row in enumerate(B)]
   for j0 in range(1,1024):
    t=j0/1024;fac=[t**i*(1-t)**(n-i)for i in range(n+1)]
    r=[dot(fac,x)for x in zip(*H)]
    if sum(k*k for k in r[1:])*10**12<=(r[0]*float(v1))**2:continue
    b=[j0**i*(1024-j0)**(n-i)*comb(n,i)for i in range(n+1)]
    w,x,y,z0=[dot(b,d)for d in zip(*B)]
    if (x*x+y*y+z0*z0)*(v1.denominator*10**6)**2>(v1.numerator*w)**2:
     return [str(u),str(F(box[2])+F(j0,1024)*(F(box[3])-F(box[2])))],F((x*x+y*y+z0*z0)*10**12,w*w)
 def visit(T,u0,u1,v0p,v1p,depth):
  nonlocal cells,peak,corner,witness
  if cells>1800 or depth>42:return None
  cells+=1
  nn=0;dd=1
  for a in T:
   for w,x,y,z in a:
    assert w>0
    s=x*x+y*y+z*z
    if s*dd>nn*w*w:nn=s;dd=w*w
  if nn*(v0.denominator*10**6)**2<=dd*v0.numerator**2:
   peak=max(peak,F(nn*10**12,dd));return True
  for i,u in [(0,u0),(-1,u1)]:
   for k,v in [(0,v0p),(-1,v1p)]:
    w,x,y,z=T[i][k]
    if 0<u<1 and 0<v<1 and (x*x+y*y+z*z)*(10**6*v1.denominator)**2>w*w*v1.numerator**2:
     witness=[str(u),str(v)];corner=F((x*x+y*y+z*z)*10**12,w*w);return False
  ax=0 if depth in (4,12,18,22,26,29,31,33,35,37,39,41) else 1
  for b,B in enumerate(halves(T,ax)):
   l,h,a,c=u0,u1,v0p,v1p
   if ax:
    if b:a=(v0p+v1p)/2
    else:c=(v0p+v1p)/2
   elif b:l=(u0+u1)/2
   else:h=(u0+u1)/2
   verdict=visit(B,l,h,a,c,depth+1)
   if verdict!=True:return verdict
  return True
 chips=[(box,tensor(T,A,W,*nominal(j)))for box,T in g['charts']]
 for box,T in chips:
  status=visit(T,*map(F,box),0)
  if status is None:
   for rect,mat0 in chips:
    hit=scout(mat0,rect)
    if hit:
     witness,corner=hit;status=False;break
  if status!=True:
   if status is None:return dict(status='numeric-open',cells=cells)
   return dict(status='fail',cells=cells,lower_on_approx_nm=isqrt(int(corner*10**12))/1e6,witness_uv=witness)
 return dict(status='pass',cells=cells,upper_on_approx_nm=(isqrt(int(peak*10**12))+1)/1e6)
def receive(packet,run):
 # Precondition: the old data and the new replies come from a single source
 # under the declared promise. No simulated hits can authenticate that premise.
 U=read('Public-20');j=U['jobs'][packet['id']];g=U['geo'][j['geom']]
 W=list(map(F,packet['weights']));h=packet['old'];M=j['t']*1000
 table=get('Plan-23.json')[str(M)]
 a=table[run['plan']]if run['obs'] else dict(points=[],ideal=table['prior_ceiling_nm'])
 assert a['points']==[r[:2]for r in run['obs']]
 if run['type']=='rounded':assert all(type(t)==int for v in run['obs']for t in v[2])
 for k,r in packet['H']:assert [round(F(t))for t in h[k]]==r
 mode=run['type'];G=F(run['gamma_nm']);D=F(a[mode])
 if D>=2*G and run['obs']:return dict(status='bound-inconclusive')
 if not run['obs']:
  X=reconstruct(j,g,W,h,[],[])
  out=classify(j,g,W,X,M-D/2)
  if out['status']!='pass':return dict(status='inconclusive')
  return dict(error_le_nm=str(D/2),contract='no-promise',**out)
 col=[] if len(run['obs'])==14 else [a['extra_column']]if len(run['obs'])==13 else [7,13]
 A=reconstruct(j,g,W,h,run['obs'],col)
 return dict(gamma_nm=str(G),error_le_nm=str(D/2),**classify(j,g,W,A,M))
if __name__=='__main__':
 hist=read('History-23');out=[]
 for packet in hist:
  r=packet['run'];d=receive(packet,r)
  print(packet['id'][:5],r['plan'],r['type'],d,flush=True)
  out.append(d)
  if 'alternate14' in packet:
   alt=dict(r,obs=r['obs'][:-1]+[packet['alternate14']])
   d=receive(packet,alt);print('alternate',d,flush=True);out.append(d)
 (P/'Decision-23.json').write_text(json.dumps(out,indent=1)+'\n',encoding='utf8')
