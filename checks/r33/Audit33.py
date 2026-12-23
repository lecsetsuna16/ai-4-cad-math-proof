"""Independent interval certificate verifier. Evaluates exact breakpoints and open cells,
without importing discovery or using its critical outer code inversion."""
import json
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
if not __debug__:raise RuntimeError("assertions required")
Z=F(0);O=F(1);H=O/2;B=F(19,4)
def parse(v):
 if isinstance(v,dict):return {k:parse(x)for k,x in v.items()}
 if isinstance(v,list):return list(map(parse,v))
 if type(v)==str:
  try:return F(v)
  except ValueError:return v
 return v
def read(f):return parse(json.loads(Path(f).read_text(encoding='utf8')))
def write(f,o):Path(f).write_text(json.dumps(o,default=str,indent=1),encoding='utf8')
def rn(v):
 n=v.numerator;d=v.denominator;k=n//d;u=2*(n-k*d)-d
 return k+int(u>0 or u==0 and k%2)
def raw(d,x,y):
 Q=1+d['W_y']*y
 l=[B*Q,Z,Z,Z,Z]
 if x<=d['crest']:
  a=((d['crest']-x)/d['crest'])**2
  l[0]+=a*Q/4;l[1]=a*Q
 for c,h,C,D in d['pieces']:
  if c-h<=x<=c+h:
   V=((x-c+h)*(c+h-x)/h**2)**2
   l=[t+V*(w*Q+b*(2*y-1))for t,w,b in zip(l,C,D)]
   l[0]-=B*V*Q
 return [Q]+l
def site(d,x,y):
 W,*r=raw(d,x,y)
 return tuple(t/W for t in r)
def eval0(R,s,u,v):return sum(x*y for x,y in zip(R,(O,s,u,v,u*v)))
def boundary(d):return [Z,O,d['crest']]+[c+a*h for c,h,*_ in d['pieces'] for a in (-1,0,1)]
def corners(d,p):
 x,y=p;r=F(d['rho_um'],100000)
 X=set([x-r,x+r]+[i for i in boundary(d)if x-r<=i<=x+r])
 return sorted({site(d,u,v)for u,v in product(X,(y-r,y+r))})
def safe(d,p):
 x,y=p;r=F(d['rho_um']+d['reserve_um'],100000)
 if r>=min(x,y,1-x,1-y):return False
 for a,b,c,e in [(F(1,20),F(3,16),Z,F(3,16)),(F(3,4),O,F(3,4),O)]:
  if max(x-r,a)<=min(x+r,b)and max(y-r,c)<=min(y+r,e):return False
 for c in d['circle_x']:
  X=min(x+r,max(x-r,c));Y=min(y+r,max(y-r,H))
  if (X-c)**2+(Y-H)**2<=d['R']**2:return False
 return True
def grid(n):return product([F(i,n)for i in range(1,n)],repeat=2)
def peak(d):
 assert d['W_y']>=0 and 0<d['s_limit']<H/2 and 0<d['gamma']<=d['s_limit']
 assert Z<d['crest']<1 and all(0<d['R']<min(c,1-c)for c in d['circle_x'])
 J=sorted((a-h,a+h)for a,h,*_ in d['pieces'])
 assert d['crest']<J[0][0] and J[-1][1]<1 and all(a<b for a,b in J) and all(p[1]<q[0]for p,q in zip(J,J[1:]))
 w=d['s_limit'];m=d['nuisance']
 for x,y,s,u,v in product(boundary(d),[Z,O],[-w,w],[-m,m],[-m,m]):
  h=eval0(site(d,x,y),s,u,v)
  assert abs(h)<=5+s and (x or h==5+s)
def rng(R,s,u,v,e):
 g=[eval0(r,s,u,v)for r in R]
 return rn(min(g)-e),rn(max(g)+e)
def emit(R,s,u,v,e,k):
 a,b=rng(R,s,u,v,e);return a<=k<=b
def scanleaf(R,s,m,e,j):
 T={-m,m}
 for a,b,c,f,h in R:
  d=(c,f)[j];assert d and not (c,f)[1-j] and not h
  for k,offset in product(range(-7,7),[-e,e]):
   q=(k+H-a-b*s-offset)/d
   if -m<q<m:T.add(q)
 T=sorted(T);X=T+[(v+w)/2 for v,w in zip(T,T[1:])]
 def codes(t):
  lo,hi=rng(R,s,*((t,Z)if not j else (Z,t)),e)
  return range(lo,hi+1)
 out={}
 for i,t in enumerate(X):
  a,b=(t,t)if i<len(T)else (T[i-len(T)],T[i-len(T)+1])
  for k in codes(t):
   g=out.setdefault(k,[a,b]);g[0]=min(a,g[0]);g[1]=max(b,g[1])
 for n,(a,b)in list(out.items()):
  assert all((n in codes(x))==((a<x<b)or(x==a and n in codes(a))or(x==b and n in codes(b)))for x in X)
  out[n]=(a,b,n in codes(a),n in codes(b))
 return out
def projection(d,tri,s,e):
 x,b,z=[corners(d,p)for p in tri];m=d['nuisance']
 A=scanleaf(x,s,m,e,0);C=scanleaf(z,s,m,e,1)
 out=[]
 for (n,U),(r,V) in product(A.items(),C.items()):
  vals=[]
  for i,j in product(range(2),repeat=2):
   for w in b:
    # Strict derivative signs ensure that an open extremal coordinate cannot be bypassed.
    assert w[2]+w[4]*V[j]!=0 and w[3]+w[4]*U[i]!=0
    vals.append((eval0(w,s,U[i],V[j]),U[2+i] and V[2+j]))
  L=min(v for v,_ in vals)-e;H0=max(v for v,_ in vals)+e
  for k in range(-7,8):
   a=L<k+H or L==k+H and k%2==0 and any(m and q-e==L for q,m in vals)
   h=H0>k-H or H0==k-H and k%2==0 and any(m and q+e==H0 for q,m in vals)
   if a and h:out.append((n,k,r))
 return sorted(out)
def check(d,r,e):
 peak(d)
 M=d['nuisance'];a=d['gamma']
 Q=[tuple(p)for p in r['plan'][:3]]
 assert len(set(Q))==3
 for i,p in enumerate(Q):
  assert safe(d,p) and all((x*2**r['b']).denominator==1 for x in p)
  R=corners(d,p)
  assert R==[tuple(v)for v in r['corners'][i]]
  for j,k in enumerate(r['signs'][i][0]):
   V=[h[j+1]+(w*h[4]if j else 0)for h in R for w in (-M,M)]
   assert [min(V),max(V)]==r['signs'][i][1][j]
   assert all(k*v>0 if k else v==0 for v in V)
 signs=[p[0]for p in r['signs']]
 for h in zip(*signs):
  if h!=(1,1,1):assert sorted(h)==[-1,0,1]
 assert all(k[0]==1 for k in signs)
 assert all(sorted(k)==[-1,0,1]for k in list(zip(*signs))[1:])
 P=projection(d,Q,-a,e);N=projection(d,Q,a,e)
 assert P and N and not any(all(u>=v for u,v in zip(a,b))for a,b in product(P,N))
 front=[p for p in P if not any(p!=q and all(i<=j for i,j in zip(p,q))for q in P)]
 if e==d['eta_um']:
  for m in r['images']:
   for j,X in enumerate([P,N]):
    T=[n[1]for n in X if [n[0],n[2]]==m['outer']]
    assert T==list(range(m['intervals'][j][0],m['intervals'][j][1]+1))
 return dict(P=P,N=N,front=front,sum=[max(map(sum,P)),min(map(sum,N))])
def coarse(d,n):
 a=d['gamma'];table=[]
 for x,y in grid(n):
  R=site(d,x,y)
  w=[rn(eval0(R,s,Z,Z))for s in [-a,a]]
  if w[0]!=w[1]:return None
  table.append(w[0])
 return table
def attack(d):
 # Counterweights are proof witnesses only. For any two sectors they allow the
 # all-neutral nominal code at every point in either sector using bounded additive offsets.
 box=d['nuisance'];g=d['gamma']
 out=[]
 for i,j in combinations(range(3),2):
  item=[]
  for s in (-g,g):
   # Component numbers 0=u only, 1=bilinear, 2=v only.
   a=4*s;q=2*a/(1-a/32)
   u,v={ (0,1):(-a,-q),(0,2):(-a,a),(1,2):(q,a) }[i,j]
   assert max(abs(u),abs(v))<=box
   gaps=[]
   for b,h,f,w in d['pieces']:
    n=1 if f[4] else 0 if f[2] else 2
    if n not in (i,j):continue
    for y in [Z,O]:
     R=site(d,b,y)
     gaps.append(abs(eval0(R,s,u,v)-eval0(R,Z,Z,Z)))
   assert len(gaps)==4 and max(gaps)<=d['eta_um']
   item.append(dict(s=s,u=u,v=v,cost=max(gaps)))
  out.append(dict(pair=[i,j],origins=item))
 assert d['s_limit']<H/2
 return out
def main():
 d=read('Dev33.json')[0]
 out=dict(two=attack(d),coarse=coarse(d,8),runs=[])
 assert out['coarse']
 for j,(v,r)in enumerate(zip([d]+read('Cases33.json'),read('Choice33.json')+read('First33.json'),strict=True)):
  peak(v)
  sel=r[-1];n=2**sel['b']
  assert sum(safe(v,x) for x in grid(n))==sel['n']
  if sel['good']:
   m=F(sel['robust_pm'],1000000)
   normal=check(v,sel,v['eta_um']);limit=check(v,sel,m)
   fail=set.intersection(*(set(projection(v,sel['plan'][:3],s,m+F(1,1000000)))for s in [-v['gamma'],v['gamma']]))
   assert fail
   row=dict(nominal=normal,limit=limit,fail=sorted(fail))
   print(j,normal['sum'],len(normal['front']),row['fail'],bool(coarse(v,n//2)),flush=True)
  elif j==5:
   row=dict(all_codes=coarse(v,n));assert row['all_codes']
   print('whole menu collides at',n)
  else:
   assert j==6 and v['pieces'][1][2][3]==F(1,10**9)
   assert abs(v['pieces'][1][2][3])*v['nuisance']+v['eta_um']<F(1,10)
   check(d,read('Choice33.json')[0][-1],F(1,10))
   row=dict(transfer_eta=F(1,10))
   print('template misses; robust transfer passed')
  out['runs'].append(row)
 write('Audit33.json',out)
if __name__=='__main__':main()
