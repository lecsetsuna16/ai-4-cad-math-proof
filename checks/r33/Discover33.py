"""Rational compact spline sections -> signed columns -> endpoint code images.
Inputs describe fields only. Independent of the witness and geometry replay modules."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product,combinations
from functools import lru_cache
import json,sys,math
O=F(1);H=O/2;Z=F(0);C=100000;B=F(19,4)
if not __debug__:raise RuntimeError('use assertions')
def parse(a):
 if type(a)==dict:return {k:parse(v) for k,v in a.items()}
 if type(a)==list:return [parse(v)for v in a]
 if type(a)==str:
  try:return F(a)
  except ValueError:pass
 return a
def read(f):return parse(json.loads(Path(f).read_text(encoding='utf8')))
def write(f,a):Path(f).write_text(json.dumps(a,indent=1,default=str),encoding='utf8')
def safe(d,x,y):
 r=F(d['rho_um']+d['reserve_um'],C)
 if min(x,y,1-x,1-y)<=r:return False
 if x+r>=F(3,4) and y+r>=F(3,4):return False
 if x+r>=F(1,20)and x-r<=F(3,16)and y-r<=F(3,16):return False
 return all(max(Z,abs(x-a)-r)**2+max(Z,abs(y-H)-r)**2>d['R']**2 for a in d['circle_x'])
def knots(d):
 return sorted([Z,O,d['crest']]+[a+t*h for a,h,_,__ in d['pieces']for t in (-1,0,1)])
def shape(y,d):return (2*y-1)/(1+d['W_y']*y)
def poly(d,x,y):
 for a,h,f,g in d['pieces']:
  if abs(x-a)<h:
   z=shape(y,d)
   p=(1-((x-a)/h)**2)**2
   b,s,u,v,m=[p*(w+z*t)for w,t in zip(f,g)]
   return (b+(1-p)*B,s,u,v,m)
 c=max(Z,1-x/d['crest'])**2
 return (B+c/4,c,Z,Z,Z)
def val(a,s,u,v):
 b,l,p,q,m=a
 return b+l*s+p*u+q*v+m*u*v
def model(d):
 assert sorted(d)==sorted('mesh_max W_y s_limit nuisance gamma rho_um eta_um reserve_um circle_x R crest pieces'.split())
 assert 0<d['gamma']<=d['s_limit']<F(1,4)and d['W_y']>=0 and 0<d['nuisance']<=2
 assert 0<=d['rho_um']<1000 and 0<=d['eta_um']<H and d['reserve_um']>=0
 assert d['circle_x']and all(d['R']<x<1-d['R']for x in d['circle_x'])
 assert 1<=d['mesh_max']<=5
 x=d['crest'];r=d['nuisance'];h=d['s_limit']
 for a,w,P,G in sorted(d['pieces']):
  assert x<a-w<a+w<1 and len(P)==len(G)==5
  x=a+w
  for y,s,u,v in product((Z,O),(-h,h),(-r,r),(-r,r)):
   e=val(poly(d,a,y),s,u,v)
   assert -5-s<=e<=5+s,(e,s)
 assert 0<d['crest']<1
def rows(d,q):
 x,y=q;h=F(d['rho_um'],C)
 X=[x-h,x+h]+[a for a in knots(d)if x-h<a<x+h]
 return tuple(sorted(set(poly(d,i,j)for i,j in product(X,(y-h,y+h)))))
def sign(low,high):return 0 if low==high==0 else 1 if low>0 else -1 if high<0 else None
def signs(d,L):
 a=d['nuisance']
 ranges=[]
 for j in [1,2,3]:
  w=[k[j]+(k[4]*v if j>1 else 0)for k in L for v in [-a,a]]
  ranges.append((min(w),max(w)))
 return tuple(sign(*u)for u in ranges),ranges
def probes(d,b):
 n=1<<b;cells={}
 for x,y in product(range(1,n),repeat=2):
  q=(F(x,n),F(y,n))
  if safe(d,*q):cells[q]=rows(d,q)
 return cells
def groups(d,cells):
 singles=[[],[]];centres=[];unusable=[]
 for q,L in cells.items():
  s,du,dv=signs(d,L)[0]
  if s!=1 or du==None or dv==None or du==dv==0:unusable.append(q);continue
  if du*dv:centres.append((q,du,dv))
  else:singles[int(du==0)].append((q,du or dv))
 return singles,centres,unusable
def leaf(rows,s,idx,orientation,W,e):
 # After orienting the leaf its nuisance coefficient is strictly positive.
 L=[(r[0]+r[1]*s,r[2+idx]*orientation)for r in rows]
 assert min(a for b,a in L)>0
 a=min(b-p*W for b,p in L)-e;z=max(b+p*W for b,p in L)+e
 out={}
 for k in range(round(a),round(z)+1):
  lo=min((k-H-e-b)/p for b,p in L)
  hi=max((k+H+e-b)/p for b,p in L)
  l,h=max(lo,-W),min(hi,W)
  if h>l or h==l and k%2==0:
   out[k]=(l,h,k%2==0 or lo<l,k%2==0 or h<hi)
 return out
def mid(L,s,i,j,e,A,D):
 # Middle coordinate decreases strictly in each of the two oriented nuisance variables.
 x,y,p,h=A;u,v,r,t=D
 lo=min(val(a,s,i*y,j*v) for a in L)-e
 hi=max(val(a,s,i*x,j*u) for a in L)+e
 a=round(lo);b=round(hi)
 if lo==a+H and not(h and t):a+=1
 if hi==b-H and not(p and r):b-=1
 assert a<=b
 return a,b
def optimizer(d,cells):
 S,M,off=groups(d,cells);g=d['gamma'];W=d['nuisance']
 @lru_cache(maxsize=20000)
 def bound(q,s,k,h,e):return leaf(cells[q],s,k,h,W,e)
 @lru_cache(maxsize=100000)
 def inner(q,s,i,j,e,A,D):return mid(cells[q],s,i,j,e,A,D)
 def conflict(P,e,full=False):
  a,b,c,i,j=P
  A,T=[bound(a,s,0,i,e)for s in [-g,g]]
  D,U=[bound(c,s,1,j,e)for s in [-g,g]]
  details=[]
  for k,m in product(sorted(A.keys()&T.keys()),sorted(D.keys()&U.keys())):
   x=inner(b,-g,i,j,e,A[k],D[m]);y=inner(b,g,i,j,e,T[k],U[m])
   l=max(x[0],y[0]);h=min(x[1],y[1])
   if l<=h:return (k,l,m)
   if full:details.append(dict(outer=[k,m],intervals=[x,y]))
  return details if full else None
 def data():
  for (a,i),(c,j),(b,k,l)in product(S[0],S[1],M):
   if i==-k and j==-l:yield a,b,c,i,j
 return data,conflict,(list(map(len,S)),len(M),len(off))
def boost(P,test,d):
 l=math.floor(d['eta_um']*1000000);u=500001
 while l+1<u:
  k=(l+u)//2
  if test(P,F(k,1000000)) is None:l=k
  else:u=k
 return l
def search(d,b):
 cells=probes(d,b);data,test,stats=optimizer(d,cells)
 row=dict(b=b,n=len(cells),all_triples=math.comb(len(cells),3),groups=stats,examined=0,good=0)
 best=None;hi=-1
 for P in data():
  row['examined']+=1
  if test(P,d['eta_um'])!=None:continue
  row['good']+=1
  if hi>=0 and test(P,F(hi+1,1000000))!=None:continue
  z=boost(P,test,d)
  if z>hi:hi=z;best=P
 if best:
  row.update(plan=best,robust_pm=hi,images=test(best,d['eta_um'],True),
   signs=[signs(d,cells[u])for u in best[:3]],corners=[cells[u]for u in best[:3]])
 return row
def solve(d):
 model(d);out=[]
 for b in range(1,d['mesh_max']+1):
  r=search(d,b);out.append(r)
  if r['good']:break
 return out
def main():
 out=[]
 for d in read(sys.argv[1]):
  a=solve(d);out.append(a)
  print([(r['b'],r['n'],r['groups'],r['examined'],r['good'],r.get('robust_pm'),r.get('plan'))for r in a],flush=True)
 write(sys.argv[2],out)
if __name__=='__main__':main()
