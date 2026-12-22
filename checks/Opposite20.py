"""Offline audit of the sealed, complete counterexamples and the good originals.
No contact with a server. All numeric decisions use integers / fractions."""
from Audit20 import *
from Exact20 import deletion,common_spot
def encode(j,X,W):
 Q,d=dec(j);assert min(W)>0 and max(W)==1
 ranges={}
 steps=[F(63,50),F(63,50),F(5000,3969)]
 for p,q,w,(a,m,h),code in zip(X,Q,W,j['w'],j['G'][5],strict=True):
  u=[x*1000/(s*j['G'][2]) for x,s in zip(p,steps)]
  odd=int(sum(abs(x-round(x))for x in u)>F(3,4))
  b,c,z=[round(x-F(odd,2))for x in u]
  assert [b,c,2*z+odd]==code
  e=[abs(x-y)*1000/(s*j['G'][2])for x,y,s in zip(p,q,steps)]
  assert max(e)<=F(1,2)and sum(e)<=F(3,4)
  assert F(a,j['wscale'])<w and (w<F(h,j['wscale']) or w==F(h,j['wscale'])==1)
  ranges.setdefault(m,[]).append(w)
 assert all(max(v)-min(v)<=F(m,j['wscale']<<30)for m,v in ranges.items())==bool(j['D'])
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
def safe(j,g,X,W):
 Q,d=dec(j);nodes=0;top=F(0)
 def walk(R,b):
  nonlocal nodes,top
  nodes+=1;assert b<=18 and nodes<=10000
  mx=F(0)
  for t in R:
   for v,x,y,z in t:
    assert v>0
    a=x*x+y*y+z*z
    if a>mx*v*v:mx=F(a,v*v)
  if mx<=F(j['t'],1000)**2:top=max(top,mx);return
  for s in [0,1]:walk(half(R,b%2,s),b+1)
 for box,T in g['charts']:walk(tensor(T,X,W,Q,d),0)
 print('original mother upper nm <=',isqrt(int(top*10**12))+1,'cells',nodes)
def main():
 for h,D in WIT.items():
  j=U['jobs'][h];g=U['geo'][j['geom']]
  check_geo(j,g,h)
  Q,d=dec(j)
  X,W=list(map(point,D['xyz'])),point(D['w'])
  encode(j,X,W)
  safe(j,g,X,W)
  old=TRACE[h]['A']['path'];new=TRACE[h]['C']['path']
  def delta(a,Y=X,w=W):
   assert a in g['addresses']or a==[32768,16384]
   return [u-v for u,v in zip(at(g,a,Y,w)[0],at(g,a,Q,d)[0])]
  def report(v):return [round(x*10**6)for x in v]
  def nmrange(v):
   n=sum(x*x for x in v)*10**12
   k=isqrt(n.numerator//n.denominator)
   return [k,k+int(k*k!=n)]
  def over(work,Y,w):
   encode(j,Y,w)
   a=work['at'];u,v=delta(a),delta(a,Y,w)
   assert nmrange(u)==work['first']and nmrange(v)==work['second']
   assert report(v)==work['reply']
   assert sum(x*x for x in v)>F(j['t'],1000)**2
  for a,y,_ in old+new:assert report(delta(a))==y
  if D['face']==1:
   for i,(a,y,r)in enumerate(old[:2]):
    Y,w=common_spot(j,g,old[i])
    assert report(delta(a,Y,w))==y and D['same_spot'][i]['at']==[44120,32766]
    over(D['same_spot'][i],Y,w)
   for L,k in [(new,'delete'),(old,'delete_old')]:
    for i in [0,1]:
     a,y,_=L[i]
     Y,w=deletion(j,g,L[i],new[1-i])
     assert report(delta(a,Y,w))==y
     over(D[k][i],Y,w)
  else:
   alt=list(W);alt[D['index']]=F(D['alt'])
   over(D['original'],X,alt)
   for a,y,_ in old:assert delta(a,X,alt)==delta(a)
   a,x,y=D['contrast'];assert report(delta(a))==x!=y==report(delta(a,X,alt))
   extra=TRACE[h]['extra'];assert extra[:2]==[a,x]
   w=list(W)
   for i,s in D['changed'].items():w[int(i)]=F(s)
   assert len(D['changed'])==4
   over(D['cancel'],X,w)
   for a,y,_ in old+new+[extra]:assert delta(a,X,w)==delta(a)
  print('PASS exact replays, re-encoding interior and opposite',h[:12])
if __name__=='__main__':main()
