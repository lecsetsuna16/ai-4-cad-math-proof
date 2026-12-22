"""Independent integer/rational checker. Standard library. No online solver,
selection rule, training, test labels or reference solution are imported.
Rebuild patches from univariate Cox-de Boor recurrences, then check a smaller
two-code certificate using diameter padding, not the producer's grouped LP."""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
from itertools import product
from math import comb,lcm,gcd,isqrt
from functools import lru_cache
import json,gzip,hashlib
P=Path(__file__).resolve().parent
def data(n):return json.load(gzip.open(P/(n+'-20.json.gz'),'rt',encoding='utf8'))
U=data('Public');WIT=data('Witness');TRACE=data('Receipts')
EPS=F(1,1<<30);k=F(189,500)
def signature(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def point(z):return tuple(map(F,z))
def dec(j):return [[F(x,j['unit'])for x in r]for r in j['X']],[F(v,j['wscale'])for l,v,h in j['w']]
def curve(axis):
 d,n,wrap,K=axis;K=list(map(F,K))
 a,b=K[d],K[-d-1]
 # On span h construct powers of the local parameter algebraically.
 out=[]
 for h in range(d,len(K)-d-1):
  if K[h+1]==K[h]:continue
  p=K[h];L=K[h+1]-p
  B={h:[F(1)]}
  for u in range(1,d+1):
   G={}
   for i in range(h-u,h+1):
    r=[F(0)]*(u+1)
    for j,z,H,s in [(i,p-K[i],K[i+u]-K[i],L),(i+1,K[i+u+1]-p,K[i+u+1]-K[i+1],-L)]:
     if H and j in B:
      for t,x in enumerate(B[j]):
       r[t]+=x*z/H;r[t+1]+=x*s/H
    G[i]=r
   B=G
  C=[]
  for r in range(d+1):
   row=Counter()
   for i,f in B.items():row[i%n]+=sum(f[q]*comb(r,q)/comb(d,q)for q in range(r+1))
   assert min(row.values())>=0 and sum(row.values())==1
   C.append({i:v for i,v in row.items()if v})
  out.append(((p-a)/(b-a),(p+L-a)/(b-a),C))
 assert out[0][0]==0 and out[-1][1]==1
 if wrap:assert out[0][2][0]==out[-1][2][-1]
 return out
def check_geo(j,g,h):
 assert h==signature([j['G'],j['W'],g['T']])
 f=j['G'];assert f[:3]==['B',j['t'],j['t']*6//5]
 q,w=dec(j);sides=[F(63,50),F(63,50),F(5000,3969)]
 for u,a in zip(q,f[-1],strict=True):
  r,s,t=a
  assert u==[x*e*F(f[2],2000)for x,e in zip([2*r+t%2,2*s+t%2,t],sides)]
 assert g['periodic']==[bool(f[3][2]),bool(f[4][2])]
 for t,(e,r),(v,a,z)in zip(w,j['W'][2],j['w'],strict=True):
  s=F(2)**(e-j['b']);assert t==s*((1<<j['b'])+r)
  assert F(v,j['wscale'])==t-s/(4 if r==0 else 2) and F(z,j['wscale'])==min(1,t+s/2)
 A=curve(f[3]);B=curve(f[4]);assert len(g['charts'])==len(A)*len(B)
 for (a,b,x),(c,d,y)in product(A,B):
  T,=[t for r,t in g['charts'] if point(r)==(a,b,c,d)]
  m,n=len(x)-1,len(y)-1
  for u,l in enumerate(x):
   for v,r in enumerate(y):
    z={i*f[4][1]+a:b*s for i,b in l.items()for a,s in r.items()}
    assert z=={i:F(t,sum(k for _,k in T[0][0])*comb(m,u)*comb(n,v))for i,t in T[u][v]}
def safe_charts(g):
 if any(g['periodic']):return set(range(len(g['charts'])))
 eps=F(g['T'][1]);pts=[]
 for ring in g['T'][4]:
  for line in ring:
   for a,b,c in line:
    assert c>0;pts.append((F(a,c),F(b,c)))
 XX,YY=zip(*pts)
 return {i for i,(r,_) in enumerate(g['charts'])if not(F(r[1])<min(XX)-eps or max(XX)+eps<F(r[0])or F(r[3])<min(YY)-eps or max(YY)+eps<F(r[2]))}
def at(g,u,X,w):
 a,b=[F(z,65536)for z in u]
 for box,t in g['charts']:
  l,r,s,h=point(box)
  if l<=a<=r and s<=b<=h:break
 else:raise AssertionError('missing chart')
 x=(a-l)/(r-l);y=(b-s)/(h-s)
 m,n=len(t)-1,len(t[0])-1
 S=Counter()
 for i,line in enumerate(t):
  for j,row in enumerate(line):
   v=x**i*(1-x)**(m-i)*y**j*(1-y)**(n-j)
   for k,z in row:S[k]+=v*z*w[k]
 z=sum(S.values());assert z>0
 return ([sum(x*X[i][k]for i,x in S.items())/z for k in range(3)],[S[i]/z for i in range(len(X))])
def pad(n,m,A):return [v*(lcm(*(comb(n,j)for j in range(n+1)))*lcm(*(comb(m,j)for j in range(m+1)))//(comb(n,i)*comb(m,k))) for i,row in enumerate(A)for k,r in enumerate(row)for v in r]
def tile(j,T,full):
 # Aggregate the products D0^2, D_group D0, (N_group D0-N0 D_group).
 # Track per-control masses only for the measurement stage.
 x=j['X'];w=[y[1]for y in j['w']];s=max(w)
 m,n=len(T)-1,len(T[0])-1
 rows=[]
 for a,r in enumerate(T):
  for b,L in enumerate(r):
   h={k:y*w[k]for k,y in L};D=sum(h.values())
   l={k:v for k,v in h.items()if w[k]<s}
   rows.append((a,b,D,sum(l.values()),[sum(h[k]*x[k][i]for k in h) for i in range(3)],[sum(l[k]*x[k][i]for k in l)for i in range(3)],h))
 A=[[[0]*(5+(len(w) if full else 0))for _ in range(2*n+1)]for _ in range(2*m+1)]
 for a,b,d,z,_,u,l in rows:
  for i,t,h,_,v,_,_ in rows:
   r=A[a+i][b+t];r[0]+=d*h;r[1]+=z*h
   for k in range(3):r[2+k]+=u[k]*h-z*v[k]
   if full:
    for k,p in l.items():r[5+k]+=p*h
 M=lcm(*(comb(2*m,t)for t in range(2*m+1)))*lcm(*(comb(2*n,t)for t in range(2*n+1)))
 return [[[v*(M//(comb(2*m,i)*comb(2*n,k)))for v in r]for k,r in enumerate(row)]for i,row in enumerate(A)]
def half(X,a,b):
 if a:X=list(zip(*X))
 n=len(X)-1
 if b:X=X[::-1]
 Y=[]
 # Closed binomial half-restriction, not the solver's repeated averaging.
 for i in range(n+1):
  Y.append([[sum(comb(i,j)*X[j][k][q] for j in range(i+1))<<(n-i) for q in range(len(R))]for k,R in enumerate(X[0])])
 if b:Y.reverse()
 return list(zip(*Y)) if a else Y
def splitcache(root):
 @lru_cache(None)
 def cell(path):
  return root if not path else half(cell(path[:-1]),(len(path)-1)%2,int(path[-1]))
 return cell
def history(j,g,H):
 Q,w=dec(j);t=F(j['t'],1000);R=[]
 for a,y,_ in H:
  assert a in g['addresses']
  z,A=at(g,a,Q,w)
  G=sum(x for x,u in zip(A,w) if u<1)
  C=[sum(x*(p[r]-z[r])/t for x,p,u in zip(A,Q,w)if u<1)for r in range(3)]
  R.append((G,C,A,[F(x,1000*j['t'])for x in y]))
 return R
def bound(j,w,dia,row,mults,H):
 D,G,x,y,z,*a=row
 assert D>0 and 0<=G<=D
 mass=[F(x,D)for x in a]
 v=[F(1000*x,D*j['t']*j['unit'])for x in (x,y,z)]
 tau=1000*j['t'];lo,hi=min(w),max(w)
 u,=[t for t in set(w) if t<1];assert hi==1 and j['D']
 l,b,h=j['w'][w.index(u)]
 upper=0
 for beta in [F(l,b),F(h,b)]:
  t=beta-1
  den=1+F(G,D)*t-EPS
  assert den>0
  V=[t*x for x in v];slack=EPS*dia
  weights=mass[:]
  for m,p in mults:
   c=F(p,65536)
   q,s,mu,yy=H[m]
   R=1+t*q
   V=[u-c*(t*z-R*y)for u,z,y in zip(V,s,yy)]
   weights=[v-c*z for v,z in zip(weights,mu,strict=True)]
   slack+=abs(c)*(EPS*(dia+max(map(abs,yy)))+(R+EPS)/(2*tau))
  if mults:P=sum(abs(v)*((beta if w[i]<1 else 1)+EPS)for i,v in enumerate(weights))
  else:P=den
  x,y,z=sorted([abs(t)+slack for t in V],reverse=True)
  r=(x*x+y*y+z*z+2*k*P*(2*x+y)+5*k*k*P*P)/den**2
  upper=max(upper,r)
 return upper
def verify(c):
 h=c['id'];j=U['jobs'][h];g=U['geo'][j['geom']]
 check_geo(j,g,h)
 Q,w=dec(j)
 t=F(j['t'],1000)
 dia=max((max(r)-min(r))/t for r in zip(*Q))
 H=history(j,g,c['history'])
 C=c['leaves'];assert {i for i,p,x in C}==safe_charts(g)
 Umax=0;N=0
 for i in safe_charts(g):
  paths={p:dict(x)for a,p,x in C if a==i}
  cell=splitcache(tile(j,g['charts'][i][1],bool(H)))
  def walk(p):
   nonlocal Umax,N
   if p not in paths:
    assert any(q.startswith(p)for q in paths)
    walk(p+'0');walk(p+'1');return
   T=cell(p);qs=paths.pop(p)
   for t,row in enumerate([v for r in T for v in r]):
    m=qs.get(t,[])
    score=bound(j,w,dia,row,m,H)
    assert score<=1,(h,i,p,t,float(score))
    Umax=max(Umax,score);N+=1
  walk('');assert not paths
 print('PASS',h[:12],'reports',len(H),'leaves',len(C),'coefficients',N,'bound nm <=',isqrt((Umax.numerator*(j['t']*1000)**2)//Umax.denominator)+1)
if __name__=='__main__':
 for c in json.loads((P/'Certificate-20.json').read_text()):verify(c)
