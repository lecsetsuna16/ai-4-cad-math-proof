"""Offline only. Find opposing complete originals and cover all fixed triples.
Online selector never imports the obstacle file or the evaluation script."""
from Discover33 import *
def realize(d,P,cells,code,s,e):
 a,b,c,i,j=P;k,r,m=code
 W=d['nuisance']
 I=leaf(cells[a],s,0,i,W,e)[k];J=leaf(cells[c],s,1,j,W,e)[m]
 def point(t):
  return i*(I[0]+t*(I[1]-I[0])),j*(J[0]+t*(J[1]-J[0]))
 def state(p,q):
  T=[val(w,s,p,q)for w in cells[b]]
  return round(min(T)-e),round(max(T)+e)
 def good(p,q):
  for key,n in zip(P[:3],code):
   T=[val(w,s,p,q)for w in cells[key]]
   if not round(min(T)-e)<=n<=round(max(T)+e):return False
  return True
 l,h=Z,O
 for _ in range(160):
  t=(l+h)/2
  u,v=point(t)
  lo,hi=state(u,v)
  if lo<=r<=hi:
   assert good(u,v);return u,v
  if lo>r:l=t
  else:h=t
 for t in [Z,O]:
  if good(*point(t)):return point(t)
 raise ValueError('no exact witness')
def many(d,e):
 C=probes(d,4);data,test,_=optimizer(d,C)
 assert all(sign in [(1,0),(0,-1),(-1,1),(0,0)] for sign in (signs(d,x)[0][1:]for x in C.values()))
 # lazy conflict generation; mark every point where the same pair has a common code
 M={p:0 for p in C}
 def interval(p,t):
  T=[val(w,*t)for w in C[p]];return round(min(T)-e),round(max(T)+e)
 out=[];done=0
 for P in data():
  a,b,c=P[:3];done+=1
  if M[a]&M[b]&M[c]:continue
  code=test(P,e)
  assert code!=None
  x,y=[(s,*realize(d,P,C,code,s,e))for s in (-d['gamma'],d['gamma'])]
  for p in C:
   l,h=interval(p,x);u,v=interval(p,y)
   if max(l,u)<=min(h,v):M[p]|=1<<len(out)
  assert M[a]&M[b]&M[c]
  out.append([x,y])
 return dict(e=e,triples=done,origins=out)
def main():
 d=read('Dev33.json')[0]
 e=F(read('Choice33.json')[0][-1]['robust_pm']+1,1000000)
 x=many(d,e);print(x['e'],x['triples'],len(x['origins']))
 write('Obstacles33.json',x)
if __name__=='__main__':main()
