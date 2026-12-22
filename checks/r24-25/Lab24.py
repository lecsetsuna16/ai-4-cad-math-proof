"""Offline source and public-data split. Not imported by the acquisition policy."""
from Pilot24 import *
from Phase24 import details
from functools import lru_cache
@lru_cache(None)
def scene(k):
 b=get('Cubes-23.json')[k];c=Frame(b['summary']['tau_nm']).norm()
 X,W=details(c,b);P=actual(c,W,X);D=reference(c)
 assert c.H==b['H']
 old=[displacement(P,D,q)for q in c.addr]
 for n,r in c.H:assert list(map(round,old[n]))==r
 return c,X,W,old,b
def other(c,X,W,b,data):
 # Reconstruct the signed basis convention from R22. Only for the adversary.
 J=get('Kernel-22.json')[str(c.M)]['uv']
 r=c.k(F(J[1]))
 K=[[a[1]*(1 if r[1]>0 else -1),a[0]*(1 if r[0]>0 else -1)]for a in c.K]
 coeff=[F(dot(row,data['times1e8']),10**17)for row in b['L9']]
 shift=[dot(coeff[2*i:2*i+2],row)for i in range(7)for row in K]
 Z=[[p[0],p[1]+s/w,p[2]]for p,s,w in zip(X,shift,W)]
 for p,q in zip(Z,c.Q):
  d=[abs(x-y)/s for x,y,s in zip(p,q,c.s)]
  assert max(d)<half and sum(d)<F(3,4)
 for v in c.Y:
  z=c.v(v)
  assert all(dot(z,shift[i:i+19])==0 for i in range(0,133,19))
 return Z
def source(k,mode):
 c,X,W,h,b=scene(k)
 if mode=='opposite':X=other(c,X,W,b,get('Pairs-24.json')[[2,3][k]])
 D=reference(c)
 xx=[[F(round(x*10**18),10**18)for x in row]for row in X]
 cheap=actual(c,W,xx)
 rigorous=actual(c,W,X)
 def answer(q):
  z=displacement(cheap,D,q)
  if any(half-abs(x-round(x))<=F(1,10**18)for x in z):z=displacement(rigorous,D,q)
  return list(map(round,z))
 return c,W,h,answer
def audit():
 from Audit23 import verify
 rows=[]
 for k in range(2):
  c,X,W,old,b=scene(k);M=c.M
  verify(b)
  A=actual(c,W,X);D=reference(c);plans=get('Plan-23.json')[str(M)]
  for case in get('Pairs-24.json'):
   if case['tau']!=M:continue
   X2=other(c,X,W,b,case);B=actual(c,W,X2)
   for i,r in c.H:
    assert displacement(B,D,c.addr[i])==old[i]and list(map(round,old[i]))==r
   pts=sorted({uv(a) for n in case['menus']for a in plans[n]['points']})
   check=[]
   for p in pts:
    assert all(0<t<1 for t in p)
    f,g=[list(map(round,displacement(Z,D,p)))for Z in [A,B]]
    assert f==g
    check.append([*p,f])
   assert len(pts)==case['n']
   witness=list(map(F,b['witnesses'][case['wi']]['uv']))
   assert all(0<t<1 for t in witness)
   z=displacement(B,D,witness)
   lower=isqrt(int(dot(z,z)*10**18))
   assert lower==case['bad_lower_1e9nm']and F(lower,10**9)>M+F(1,4)
   sep,a,bad=case['separator'];p=uv(sep)
   assert all(0<t<1 for t in p)
   y=[round(displacement(Z,D,p)[1])for Z in [A,B]]
   assert y==[a,bad]and a!=bad
   print('PASS',M,case['menus'],len(check),lower,y,flush=True)
   rows.append(dict(tau=M,plan=case['menus'],new_common=check,old_common=289,bad_nm_lower=lower/1e9,split=[*sep,y]))
 write('Collision-24.json',rows)
if __name__=='__main__':audit()
