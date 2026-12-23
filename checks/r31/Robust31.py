"""Public input only. Exact finite physical-grid separation under componentwise placement boxes.
All normalized positions are fractions of 100 mm. dz, gamma, rho, eta and reserve in micrometres.
"""
from fractions import Fraction as F
from math import isqrt,ceil,floor
from itertools import product
from pathlib import Path
from functools import lru_cache
import json,sys
D=Path(__file__).resolve().parent
O=F(0);H=F(1,2);A=F(1);U=100000
C=(H,F(3,8));W=(F(4,5),F(8,5))
if not __debug__:raise RuntimeError('enable checks')
def parse(y):
 if isinstance(y,list):return list(map(parse,y))
 if isinstance(y,dict):return {k:parse(v)for k,v in y.items()}
 if type(y)==str:
  try:return F(y)
  except ValueError:pass
 return y
def load(path):return parse(json.loads(Path(path).read_text(encoding='utf8')))
def dump(name,data):Path(name).write_text(json.dumps(data,default=str,separators=(',',':')),encoding='utf8')
def setup(z):
 assert sorted(z)==sorted(['radius','K','bounds','centres','delta','reserve','gamma','rho','eta','max_bits','contract','free','tol'])
 assert z['delta']==1 and z['tol']==5 and list(C)==z['centres']and z['free']=='left-nine'
 assert W[0]<=z['bounds'][0]<=z['bounds'][1]<=W[1]
 assert z['contract']in ('hard','review') and z['gamma']>0 and min(z['eta'],z['rho'],z['reserve'])>=0
 assert F(7,32)<=z['radius']<=F(9,32)and len(z['K'])==2 and all(19<=k<=25 for k in z['K'])
 assert 1<=z['max_bits']<=14 and z['rho']*2**z['max_bits']<U and z['gamma']<=F(1,20)
 R=z['radius']
 assert (C[1]-F(3,16))**2+(H-F(3,16))**2>R*R
 return [(H-R**2)**2,H**2-(R-F(1,8))**2]
def cap(q,K,t):return t*(1-q)/(q*(K-t))
def zval(q,K,w):return K*w*q/(1-q+q*w)
def peak(Z,i,w):
 return max(zval(M,k,w)for M,k in zip([setup(Z)[i],H*H],Z['K']))
def levels(Z,i):
 return [min(cap(q,K,v)for q,K in zip([setup(Z)[i],H*H],Z['K']))for v in [5-Z['gamma'],5,5+Z['gamma']]]
def initial(Z):
 # Every start requires a genuine nonempty input interval. Handle already certain certificates first.
 wl,wh=Z['bounds']
 b=[(peak(Z,i,wl),peak(Z,i,wh))for i in range(2)]
 g=Z['gamma']
 if Z['contract']=='hard':
  p=any(lo<=5-g for lo,hi in b);n=any(hi>=5+g for lo,hi in b)
  return 'conflict'if not p and not n else 'pass'if not n else 'reject'if not p else 'both'
 if max(x[1]for x in b)<=5:return 'pass'
 if min(x[0]for x in b)>5:return 'reject'
 if min(x[0]for x in b)>5-g and max(x[1]for x in b)<5+g:return 'review'
 return 'both'
def strip(z,i,goal):
 a,t,b=levels(z,i)
 return {'hard':(a,b),'lo':(a,t),'hi':(t,b)}[goal]
def span(q,r):
 a,b=q-r,q+r
 return min(a*(1-a),b*(1-b)), (H*H if a<=H<=b else max(a*(1-a),b*(1-b)))
def interval(u,v,r):
 a,b=span(u,r);c,d=span(v,r);return 4*a*c,4*b*d
def disk(x,y,c,r):
 return sum(max(O,abs(d)-r)**2 for d in (x-c,y-H)),sum((abs(d)+r)**2 for d in(x-c,y-H))
def safe(z,q,branches,extra=O):
 x,y=q;r=F(z['reserve']+z['rho']+extra,U)
 # Closed box strictly inside one strip. Unknown L holes lie in [1/20,3/16] x [0,3/16].
 if min(x,2-x,y,1-y,abs(x-1))<=r:return False
 if x+r>=F(7,4)and y+r>=F(3,4):return False
 if x+r>=F(1,20)and x-r<=F(3,16)and y-r<=F(3,16):return False
 return all(disk(x,y,C[j],r)[0]>z['radius']**2 for j in branches)
def safeJ(z,x,y,r):
 if min(x,1-x,y,1-y)<=r or y-r<=F(3,16):return None
 t=z['radius']**2
 a,b=disk(x,y,C[0],r);c,d=disk(x,y,C[1],r)
 if a>t and d<t:return True
 if c>t and b<t:return False
 return None
def qualify(z):
 r=F(z['rho']+z['reserve'],U)
 for p in range(1,7):
  L=[]
  for x,y in product([F(i,2**p)for i in range(1,2**p)],repeat=2):
   a=safeJ(z,x,y,r)
   if a==None:continue
   l,h=0,100000
   while h-l>1:
    m=(l+h)//2
    if safeJ(z,x,y,F(m,U))!=None:l=m
    else:h=m
   L.append((-l,x,y,a))
  if L:
   d,x,y,a=min(L)
   return dict(p=p,xy=[x,y],centered_code=int(a),safe_radius_um=-d)
def signed(z,i,goal,x,y):
 side=int(x>=1);K=z['K'][side]
 w0,w1=strip(z,i,goal)
 mn,mx=interval(x-side,y,F(z['rho'],U))
 a=zval(mx,K,w0)+z['eta'];b=zval(mn,K,w1)-z['eta']
 lower=round(a);upper=floor(b+H)if goal=='lo' else round(b)
 if lower>=upper:return None
 return dict(cut=lower,least=upper,left=a,right=b,B=[mn,mx],slack=min(lower+H-a,b-(lower+H)))
def first_j(n,k):
 # First integer j in [1,n/2] with j(n-j)>=k.
 if k<=0:return 1
 if 4*k>n*n:return n//2+1
 return max(1,(n-isqrt(n*n-4*k)+1)//2)
def raw_band(K,t,w):
 q=t/(w*(K-t)+t)
 return q
def orbit(n,i,j,h):
 for x,y in sorted(set(product((i,n-i),(j,n-j)))):
  yield (F(x,n)+h,F(y,n))
def bands(z,i,goal,n):
 # Necessary condition includes closed ties before the actual adversarial test.
 a,b=strip(z,i,goal)
 for h,K in enumerate(z['K']):
  # z <= 25*1.6*1/4, so half thresholds 0.5..9.5 exhaust the nominal images.
  for s in range(10):
   t=s+H;l=raw_band(K,t,b);r=raw_band(K,t,a)
   if l>H*H:continue
   for k in range(1,n//2+1):
    den=4*k*(n-k)
    j1=first_j(n,ceil(n**4*l/den));j2=first_j(n,floor(n**4*r/den)+1)
    for j in range(j1,j2):
     yield h,k,j
def search(z,i,goal,b):
 n=1<<b;hits=[];nominal=robust=legal=0
 for h,k,j in sorted(set(bands(z,i,goal,n))):
  nominal+=1
  r=signed(z,i,goal,F(k,n)+h,F(j,n))
  if not r:continue
  robust+=1
  for x,y in orbit(n,k,j,h):
   if safe(z,(x,y),[i]):legal+=1
   if safe(z,(x,y),[0,1]):hits.append(dict(xy=[x,y],side=h,**r))
 return sorted(hits,key=lambda a:(-a['slack'],a['side'],a['xy'])),dict(envelope_orbits=nominal,robust_orbits=robust,conditional=legal,common=len(hits))
def solve(z):
 start=initial(z);out=dict(initial=start)
 if start!='both':return out
 L,R=levels(z,0),levels(z,1)
 if not(z['bounds'][0]<R[0]<R[2]<L[0]<L[2]<z['bounds'][1]):
  return dict(out,reason='unhandled overlap or truncated prior')
 out.update(J=qualify(z),weights=[L,R],levels=[])
 goals=[(i,j)for i in (0,1) for j in (['hard']if z['contract']=='hard'else ['lo','hi'])]
 # Best available tables at each bit depth. Stop one level after first common success.
 first=None
 for b in range(1,z['max_bits']+1):
  best={};stats={}
  for i,g in goals:
   h,s=search(z,i,g,b);key=str(i)+g
   stats[key]=s
   if h:best[key]=h[0]
  out['levels'].append(dict(b=b,counts=stats,best=best))
  if len(best)==len(goals) and out['J']and b>=out['J']['p']:
   if first:break
   first=b
 out['common_b']=first
 out['conditional_from']=next((r['b']for r in out['levels']if all(x['conditional']for x in r['counts'].values())),None)
 return out
def main():
 rows=load(sys.argv[1]);out=[]
 for j,z in enumerate(rows):
  a=solve(z);out.append(a)
  print(j,a['initial'],a.get('common_b'),a.get('conditional_from'),flush=True)
 dump(sys.argv[2],out)
if __name__=='__main__':main()
