"""Independent receiver-side rational audit. Standard library only. No proposal imports.
The only geometry source here is the public frame. Check the BCC and weight codes
with the original rounding convention, not the LP tolerances."""
from pathlib import Path
from fractions import Fraction as F
from math import isqrt,lcm
from collections import Counter
from functools import lru_cache
from itertools import product
import gzip,json,hashlib
P=Path(__file__).parent
def read(name):return json.load(gzip.open(P/(name+'.json.gz'),'rt',encoding='utf8'))
def emit(name,x):
 (P/(name+'.json.gz')).write_bytes(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def check_files():
 for l in (P/'Frozen-21.txt').read_text().splitlines():
  digest,f=l.split('  ');assert hashlib.sha256((P/f).read_bytes()).hexdigest()==digest
def axis(a,q):
 d,n,period,t=a;K=list(map(F,t))
 x=K[d]+F(q,65536)*(K[-1-d]-K[d])
 span=next(i for i in range(d,len(t)-d-1) if K[i]<=x<K[i+1] or K[i]<x==K[i+1]==K[-1-d])
 # Cox-de Boor, in the physical index quotient at the seam.
 z={span:F(1)}
 for p in range(1,d+1):
  Y=Counter()
  for i,r in z.items():
   v=K[i+p]-K[i]
   if not v:continue
   Y[i]+=(x-K[i])*r/v;Y[i-1]+=(K[i+p]-x)*r/v
  z=Y
 out=Counter()
 for i,r in z.items():
  if not period:assert 0<=i<n
  if r:out[i%n]+=r
 assert sum(out.values())==1 and min(out.values())>0
 return out
def over(r,t):
 return sum(max(0,2*abs(i)-1)**2 for i in r)>(2000*t)**2
def encode(j,z):
 h,p=z
 assert len(h)==len(p)==len(j['X'])
 R=2**44;S=2**36
 width=[F(63,50),F(63,50),F(5000,3969)]
 groups={};D=j['wscale']
 for i,a in enumerate(j['G'][-1]):
  # Exact encode, scaled back to lattice units.
  r=[(F(z,j['unit'])+F(f*j['t'],1000*S))*1000/(j['G'][2]*u)for z,f,u in zip(j['X'][i],p[i],width,strict=True)]
  odd=int(sum(abs(e-round(e))for e in r)>F(3,4))
  u,v,w=[round(e-F(odd,2))for e in r]
  assert [u,v,2*w+odd]==a
  e,r=j['W'][2][i];V=F(2)**(e-j['b'])*(r+(1<<j['b']))
  l,m,a=j['w'][i];assert V==F(m,D)
  L=V-F(2)**(e-j['b'])/(4 if r==0 else 2)
  H=V+F(2)**(e-j['b'])/2
  if l==a:assert l==m==D
  else:assert F(l,D)==L and F(a,D)==min(1,H)
  assert L<V*(1+F(h[i],R))<H and V*(1+F(h[i],R))<=1
  groups.setdefault(m,[]).append(i)
 assert max((R+a)*r[1]for a,r in zip(h,j['w']))==D*R
 return groups
def near(n,d):
 a,r=divmod(n,d);return a+int(2*r>d or (2*r==d and a&1))
def report(p,t):return tuple(near(x*1000*t,p[3])for x in p[:3])
def large(p):return sum(x*x for x in p[:3])>p[3]**2
def mix(a,b,t):return [(t.denominator-t.numerator)*x+t.numerator*y for x,y in zip(a,b)]
def rng(u,v):return [(min(x,y),max(x,y))for x,y in zip(u,v)]
def ov(a,b):return all(x[0]<=y[1]and y[0]<=x[1]for x,y in zip(a,b))
class Audit:
 def __init__(self,j,g):
  self.j=j;self.g=g;self.a=g['addresses'];self.t=j['t']
  self.dia=F(1000*sum(max(x)-min(x)for x in zip(*j['X'])),j['unit']*j['t'])
  self.memo={}
 def co(self,k):
  if k not in self.memo:
   j=self.j;u,v=self.a[k];n=j['G'][4][1]
   r={i*n+l:w*z for (i,w),(l,z)in product(axis(j['G'][3],u).items(),axis(j['G'][4],v).items())}
   b=lcm(*(a.denominator for a in r.values()))
   W={i:int(t*b)*j['w'][i][1]for i,t in r.items()}
   V=sum(W.values());Q=[sum(x*j['X'][i][l]for i,x in W.items())for l in range(3)]
   self.memo[k]=(V,Q,[(i,w,*j['X'][i])for i,w in W.items()])
  return self.memo[k]
 def at(self,z,k):
  h,p=z;V,Q,L=self.co(k)
  u=self.j['unit']*self.t;S=1000<<36
  d=x=y=z0=0
  for i,w,a,b,c in L:
   v=w*((1<<44)+h[i])
   r,s,t=p[i];x+=v*(a*S+r*u);y+=v*(b*S+s*u);z0+=v*(c*S+t*u);d+=v
  return [V*x-S*d*Q[0],V*y-S*d*Q[1],V*z0-S*d*Q[2],u*d*V*(1<<36)]
 def enc(self,z,history):
  G=encode(self.j,z);h=z[0]
  eq=all(max(h[i]for i in v)-min(h[i]for i in v)<=1<<14 for v in G.values())
  assert eq==bool(self.j['D'])
  for k,y in history:assert report(self.at(z,k),self.t)==tuple(y)
  return G
 def verify(self,f):
  if 'anchor'not in f:return
  A=f['anchor'];G=self.enc(A,f['prefix']);m=max(map(abs,A[0]))
  assert F(m,(1<<44)-m)*self.dia<=F(3,20)
  for r in f.get('rays',[]):
   B=r['end'];self.enc(B,f['prefix'])
   assert any(a==b==0 and self.j['w'][i][1]==self.j['wscale']for i,(a,b)in enumerate(zip(A[0],B[0])))
   if not self.j['D']:
    assert any(A[0][i]-A[0][j]>1<<14 and B[0][i]-B[0][j]>1<<14 for ids in G.values()for i,j in product(ids,repeat=2))
   u,v=F(r['good']),F(r['bad']);assert 0<u<v<1
   p=self.at(A,r['k']);q=self.at(B,r['k'])
   bmax=max(abs((1-u)*i+u*j)for i,j in zip(A[0],B[0]))
   assert bmax*self.dia<=F(3,20)*((1<<44)-bmax)
   assert large(q) and large(mix(p,q,v))
   assert isqrt(sum(x*x for x in q[:3])*(1000*self.t)**2)//q[3]==r['peak_nm']
 def action(self,f,i):
  a=self.at(f['anchor'],i);z=report(a,self.t)
  same=match=clear=direct=tail=gap=0;W=[];V=[]
  for r in f['rays']:
   b=self.at(r['end'],i)
   s=report(b,self.t)
   x=report(mix(a,b,F(r['good'])),self.t)
   y=report(mix(a,b,F(r['bad'])),self.t)
   gap+=min(1000*self.t,max(abs(t-u)for t,u in zip(s,z)))
   same+=int(z==s);match+=int(x==y);clear+=int(x!=z);direct+=int(over(s,self.t))
   W.append(rng(z,x));V.append(rng(y,s))
   tail+=int(over([max(l,-h,0)for l,h in V[-1]],self.t))
  return same,(sum(ov(x,y)for x,y in product(W,V)),match,-clear,-tail,-direct,-gap,i)
def main(full=False):
 check_files();U=read('Public-20');E=read('Evidence-21');L=read('Ledger-21')['jobs'];stats=Counter()
 for ix,(h,book)in enumerate(E.items()):
  j=U['jobs'][h];g=U['geo'][j['geom']];v=Audit(j,g)
  for x in book:
   v.verify(x);stats[x['status']]+=1
   if x.get('rays'):
    stats['certified']+=len(x['rays'])
    if full:
     bad={p[0] for p in x['prefix']}
     pool={i:v.action(x,i)for i in range(len(v.a))if i not in bad}
     assert min(pool,key=lambda i:pool[i][0])==x['rank']['P']
     assert min(pool,key=lambda i:pool[i][1])==x['rank']['R']
     stats['candidate_vectors']+=len(pool)
  for k,trial in L[h].items():
   history=[]
   for s in trial['steps']:
    i=s['ix'];assert v.a[i]==s['a']
    if 'search'in s:
     x=book[s['search']];assert x['prefix']==history
     if x.get('rays'):
      assert i==x['rank']['P' if k=='P'else 'R']
      p,r=v.action(x,i);w=s['probe']
      assert w['split']==len(x['rays'])-p and w['clear']==-r[2]and w['ambiguous']==r[0]
    history.append([i,s['y']])
  if full and (ix+1)%10==0:print('verified',ix+1,flush=True)
 print('PASS reconstructed',stats)
if __name__=='__main__':
 import sys
 main('--full'in sys.argv)
