"""Alternative global upper checker. Build cardinal nets by a single 14x14
inverse on the kernel including missing control entries. Bound the response of
these nets by direct binomial restriction, independently of Upper23."""
from Audit23 import *
from functools import lru_cache
@lru_cache(None)
def restrictions(d):
 # integer weights, all with denominator 16**d, from blossoms on 16 intervals
 rows=[]
 for a in range(16):
  for i in range(d+1):
   v=[1]
   for b in [a]*(d-i)+[a+1]*i:
    v=[s*(16-b)+t*b for s,t in zip(v+[0],[0]+v)]
   assert min(v)>=0 and sum(v)==16**d
   rows.append(v)
 return rows
def matrix(j,pts,K,columns):
 A=[]
 for u,v in pts:
  U=axis(j['G'][3],u);V=axis(j['G'][4],v)
  l=[sum(x*c[k]for k,x in V.items())for c in K]
  A.append([U[i]*s for i in range(7)for s in l])
 for q in columns:
  A.append([c[q]*int(i==3)for i in range(7)for c in K])
 D=solve(A,[[F(i==j)for j in range(14)]for i in range(14)])
 return D
def grids(g,K,D):
 B=10**24
 for _,T in g['charts']:
  G=[]
  for r in range(7):
   A=[]
   for row in T[r]:
    assert all(i//19==r for i,t in row)
    v=[sum(t*a[i%19]for i,t in row)/sum(t for i,t in row) for a in K]
    # exact inversion, then floor cardinal coefficients for efficient subdivision
    A.append([int((v[0]*a+v[1]*b)*B//1)for a,b in zip(D[2*r],D[2*r+1])])
   G.append(A)
  for u in restrictions(6):
   H=[[dot(u,c)for c in zip(*p)] for p in zip(*G)]
   J=list(zip(*H))
   for w in restrictions(10):
    yield [abs(dot(w,t))+16**16 for t in J],B*16**16
def check(g,K,D,n):
 out={}
 for row,z in grids(g,K,D):
  a=sum(row[:n]);b=sum(row[n:])
  for M in (5000,50000):
   e,f=out.get(M,(0,0))
   raw=b*1691000*M
   out[M]=(max(e,raw),max(f,raw+1732051*a))
 return {M:(F(e,z*10**6),F(f,z*10**6))for M,(e,f) in out.items()}
def main():
 C=get('Cubes-23.json');tables=get('Plan-23.json')
 g0=None
 for body in C[:2]:
  j,g,H,K=base(body['summary']['id'])
  if g0:assert j['G'][3:5]==g0 and g['charts']==ch
  g0=j['G'][3:5];ch=g['charts']
 assert F(1732051,10**6)**2>3
 assert F(1691,1000)**2>4*(F(3,2)**2/4+F(3,2)**2/16)
 assert F(1691,1000)**2>F(5,4)*(F(6,5)*max(F(63,50),F(5000,3969)))**2
 for key,item in tables['5000'].items():
  if key=='prior_ceiling_nm':continue
  points=item['points'];n=len(points)
  assert n in [12,13,14]and len({tuple(x)for x in points})==n
  assert all(0<x<65536 and 0<y<65536 and [x,y]not in g['addresses']for x,y in points)
  D=matrix(j,points,K,[] if n==14 else [item['extra_column']]if n==13 else[7,13])
  F0=check(g,K,D,n)
  for body in C[:2]:
   j,g,H,K=base(body['summary']['id']);M=j['t']*1000
   t=tables[str(M)][key]
   assert t['points']==points and t['extra_column']==item['extra_column']
   w=min(F(l,j['wscale'])for l,_,_ in j['w'])
   e,f=F0[M]
   assert e<=F(t['ideal'])*w and f<=F(t['rounded'])*w
  print('PASS exact inverse and both diameters',key,flush=True)
if __name__=='__main__':main()
