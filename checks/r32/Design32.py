"""Continuous-source solver. Standard library only. All certification arithmetic rational.
Integer code at s and nuisance interval; right germs are pairs (base,slope).
"""
import json,sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path
Z=F(0);H=F(1,2);O=F(1);C=100000
if not __debug__:raise ValueError('assertions required')
def norm(x):
 if isinstance(x,dict):return {k:norm(v)for k,v in x.items()}
 if isinstance(x,list):return list(map(norm,x))
 if isinstance(x,str):
  try:return F(x)
  except ValueError:pass
 return x
def read(file):return norm(json.loads(Path(file).read_text(encoding='utf8')))
def write(f,obj):Path(f).write_text(json.dumps(obj,default=str,indent=1),encoding='utf8')
def profile(d,y):return ((1+d['g']*y)/(1+d['q']*y),(1+d['h']*y)/(1+d['q']*y))
def check(d):
 assert set(d)==set('A T q g h D limit gamma centers radius eta_nm rho_um reserve_um contract b maxstretch'.split())
 assert d['contract']in ('hard','review')and 1<=d['b']<=5
 assert 0<d['gamma']<d['limit']and 0<=d['rho_um']<=1000 and 0<=d['eta_nm']<=400
 assert 0<d['reserve_um']<=4000 and d['maxstretch']>=1
 assert d['q']>=0 and d['A']>0 and d['T']>0 and d['D']>0
 assert d['centers']and all(F(33,100)<=c<=F(3,5) for c in d['centers'])and 0<d['radius']<=F(3,10)
 G,T=zip(profile(d,Z),profile(d,O))
 assert min(G)>0 and min(T)>0
 M=d['A']*max(G)*d['limit'];p=d['D'];B=d['T']*max(T)
 assert 2*p>4*M+3*B and 5-d['limit']-p-M-B>-3
 assert d['limit']<H
 # Single-probe impossibility: cover near the crest by bin 5 and both tails by exact cancellation.
 g=d['gamma'];h=g*d['A']*max(G);a=d['T']*min(T)
 for m in range(1,1024):
  t=F(m,1024)
  if p*t*t+g+h*t**4>=H:break
  if min(a*t**3-h*t**4,a-h)>=g:return t
 return None
def coeff(d,x,y):
 r=x-1;g,h=profile(d,y)
 return 5-d['D']*r*r,1+d['A']*r**4*g,d['T']*r**3*h
def val(v,s,t):return v[0]+v[1]*s+v[2]*t
def guard(d,x,y,r,cs):
 # y=1/2 is a real support seam. x=1 is an artificial partition.
 if min(x,2-x,y,1-y,abs(y-H))<=r:return False
 if x+r>=F(7,4) and y+r>=F(3,4):return False
 if x+r>=F(1,20)and x-r<=F(3,16)and y-r<=F(3,16):return False
 return all(max(Z,abs(x-c)-r)**2+max(Z,abs(y-H)-r)**2>d['radius']**2 for c in cs)
def sites(d,b,cs=None):
 n=2**b;cs=d['centers']if cs is None else cs
 return [(x,y)for x,y in product([F(j,n)for j in range(1,2*n)],[F(j,n)for j in range(1,n)])
   if guard(d,x,y,F(d['reserve_um']+d['rho_um'],C),cs)]
def row(d,xy,eps=None):
 x,y=xy;assert x!=1
 p=F(d['rho_um'],C);e=F(d['eta_nm'],1000)if eps==None else eps
 l=1 if x>1 else -1
 assert abs(x-1)>p
 # Each unrounded endpoint is an extremum over two y corners.
 def line(x,y,a):
  c,w,h=coeff(d,x,y)
  return c+a,w,h
 return (l,tuple(line(x+l*p,y+a*p,-e)for a in (-1,1)),tuple(line(x-l*p,y+a*p,e)for a in (-1,1)))
def codes(R,s,forward=False):
 sg,mxlo,mnhi=R
 z={}
 # A bound (v,r) denotes v+r*epsilon if forward, v otherwise.
 for n in range(-4,7):
  def thresh(lines,k,low):
   a=[((k-c-w*s)/h,-w/h if forward else Z)for c,w,h in lines]
   return min(a)if low else max(a)
  low=thresh(mnhi,n-H,True)if sg>0 else thresh(mxlo,n+H,True)
  high=thresh(mxlo,n+H,False)if sg>0 else thresh(mnhi,n-H,False)
  if low>(O,Z)or high<(-O,Z):continue
  a,b=max(low,(-O,Z)),min(high,(O,Z))
  if a<b or a==b and n%2==0:
   z[n]=(a,b,n%2==0 or low<a,n%2==0 or b<high)
 return z
def intersect(A,B):
 a,b,p,q=A;c,d,r,s=B
 l=max(a,c);h=min(b,d)
 if l<h:return (l,h)
 if l==h and (l>a or p)and(h<b or q)and(l>c or r)and(h<d or s):return l,h
def images(M,N):
 return {(a,b)for a,u in M.items()for b,v in N.items()if intersect(u,v)}
def levels(d):
 return [(-d['gamma'],False),(d['gamma'],False)]if d['contract']=='hard'else [(-d['gamma'],False),(Z,True),(Z,False),(d['gamma'],False)]
def mats(d,xy,e=None):
 R=row(d,xy,e)
 return [codes(R,s,g)for s,g in levels(d)]
def tests(A,B,report=False):
 out=[]
 for i in range(0,len(A),2):
  P=images(A[i],B[i]);N=images(A[i+1],B[i+1])
  if P&N and not report:return False
  out.append([sorted(P),sorted(N),sorted(P&N)])
 return out if report else True
def safe_pair(d,u,v,e):
 return tests(mats(d,u,e),mats(d,v,e))
def margin(d,a,b):
 l,h=int(1000*d['eta_nm']),1000000
 assert not safe_pair(d,a,b,F(h,10**6))
 while h>l+1:
  v=(l+h)//2
  if safe_pair(d,a,b,F(v,10**6)):l=v
  else:h=v
 return l
def legal(d,b):
 P=sites(d,b)
 return [q for q in P if q[0]<1],[q for q in P if q[0]>1]
def scan(d,b):
 L,R=legal(d,b)
 v={p:mats(d,p)for p in L+R}
 ok=[(x,y)for x,y in product(L,R)if tests(v[x],v[y])]
 return L,R,ok
def nompair(d,b):
 g=d['gamma'];l=sites(d,b)
 for t in [Z,-H,H,-O,O]:
  if all(round(val(coeff(d,*q),-g,t))==round(val(coeff(d,*q),g,t))for q in l):return [-g,g,t,len(l)]
def solve(d):
 r=check(d)
 sol={'cut':r,'steps':[]}
 for b in range(1,d['b']+1):
  L,R,W=scan(d,b)
  sol['steps'].append(dict(b=b,legal=[len(L),len(R)],pairs=len(W),same=nompair(d,b)))
  if not W:continue
  # Monotone maximization: compare one new level to the current best before bisection.
  best=-1;pick=None
  for x,y in W:
   if best>=0 and not safe_pair(d,x,y,F(best,10**6)):continue
   e=margin(d,x,y)
   key=(-e,abs(x[1]-y[1]),x,y)
   if not pick or key<pick:pick=key;best=e
  a,h=pick[2:]
  sol.update(b=b,xy=[a,h],eta_pm=best,edges=tests(mats(d,a),mats(d,h),True))
  break
 return sol
def main():
 answers=[]
 for d in read(sys.argv[1]):
  sol=solve(d);answers.append(sol)
  print(sol['cut'],sol['steps'],sol.get('xy'),sol.get('eta_pm'),flush=True)
 write(sys.argv[2],answers)
if __name__=='__main__':main()
