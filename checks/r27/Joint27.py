"""Stand-alone interval checker for actual receipts. No generator, truth, or selector.
All strips are closed outer relaxations. The protocol assumes authenticated sources."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from math import lcm
import json,sys
D=Path(__file__).resolve().parent
g=F(1,10**7)
@lru_cache(None)
def plan(key):
 return json.loads((D/'Plans-27.json').read_text())['plans'][key]
def direct(key,i,j):
 if key=='A':
  assert 512<=i<=7680 and 512<=j<=7680
  f=lambda i,j,l,s:F(7168**2*l+s*(7168*(i-512)+j-512),100*7168**2)
  u,v=f(i,j,17,15),f(j,i,68,22);Q=1<<30
 else:
  P=plan(key);n=1<<P['p'];Q=1<<P['b']
  assert 0<i<n and 0<j<n and n//P['g']<=j<=n-n//P['g']
  alt=[]
  for l,a in zip(P['first_column'],P['bands']):
   w=F(a['width']);r=F(a['t'])/5
   if 0<=i-l<a['C'] and abs(j-i)<=a['pad']:
    u=r-w+F(2*(i-l),a['C']-1)*w
    v=u+F(5*(j-i),P['K']*(a['C']-1))*w
    alt.append((u,v))
  assert len(alt)==1
  u,v=alt[0]
 def even(t):
  a,b=divmod(t.numerator*Q,t.denominator)
  return F(a+int(2*b>t.denominator or 2*b==t.denominator and a%2==1),Q)
 u,v=even(u),even(v)
 assert 0<u<1 and 0<v<1 and v>=u/4
 return u,v
def forms(key,i,j):
 u,v=direct(key,i,j)
 if key=='A':
  return [(u*(F(24,25)*(1-u)+F(12,13)*u),-u*(F(7,25)*(1-u)+F(5,13)*u)),(v*(F(7,25)*(1-v)+F(5,13)*v),v*(F(24,25)*(1-v)+F(12,13)*v))]
 return [(u,u**2+u*v,v)]
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def cross(a,b):
 r,s,t=a;u,v,w=b;return [s*w-t*v,t*u-r*w,r*v-s*u]
def cells(k,packet):
 G=([((1,0),4),((-1,0),-3),((0,1),4),((0,-1),-3)]if k=='A'else
 [((10,0,0),31),((-10,0,0),-29),((0,100,0),1),((0,-100,0),1),((0,0,10),21),((0,0,-10),-19)])
 for i,j,r in packet:
  assert len(r)==3 and r[1]==0 and (k=='A'or r[2]==0)
  for a,t in zip(forms(k,i,j),r[::2]):
   q=lcm(2,*(x.denominator for x in a))
   G.extend((tuple(int(s*q*x)for x in a),q//2+s*q*t)for s in(-1,1))
 return G
def bounds(k,packet):
 H=cells(k,packet);cand=[]
 if k=='A':
  for ((a,b),r),((c,d),s)in combinations(H,2):
   v=a*d-b*c
   if not v:continue
   x=(r*d-s*b)*(-1 if v<0 else 1);y=(a*s-c*r)*(-1 if v<0 else 1)
   if all(h*x+i*y<=e*abs(v)for (h,i),e in H):cand.append(F(x*x+y*y,v*v))
  if not cand:return None
  hi=max(cand)
  for (a,b),r in H:
   t=a*a+b*b
   if t and all((h*a+i*b)*r<=e*t for (h,i),e in H):cand.append(F(r*r,t))
  return min(cand),hi,None
 for (a,x),(b,y),(c,z)in combinations(H,3):
  cof=cross(b,c);dv=dot(a,cof)
  if not dv:continue
  w=[(x*s+y*t+z*r)*(1 if dv>0 else -1)for s,t,r in zip(cof,cross(c,a),cross(a,b))]
  dv=abs(dv)
  if all(sum(v*q for v,q in zip(h,w))<=t*dv for h,t in H):
   cand.append((F(w[0]+2*w[1]+w[2],dv),F(w[0],dv)))
 if not cand:return None
 e,t=zip(*cand)
 return min(e),max(e),max(t)-min(t)
def signs(k,r):
 if not r:return {'conflict'}
 a,b,w=r;expo=2 if k=='A'else 1;S=set()
 if b<=5**expo:S.add('pass')
 if a>5**expo:S.add('fail')
 if a>(5-g)**expo and b<(5+g)**expo:S.add('review')
 return S or {'unresolved'}
def main():
 for t in json.loads((D/(sys.argv[1]if len(sys.argv)>1 else 'Packets-27.json')).read_text()):
  r=bounds(t['plan'],t['packet'])
  print(t['plan'],sorted(signs(t['plan'],r)), 'squared'if t['plan']=='A'else'nm',None if not r else tuple(float(x)for x in r[:2]))
if __name__=='__main__':main()
