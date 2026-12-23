"""Boundary-fixed landmark insertion, no external mesh package. Exact infinity norms."""
from Design32 import *
from itertools import permutations
def det(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def edges(a):return list(zip(a,a[1:]+a[:1]))
def inside(t,p):return tuple((det(u,v,p)>0)-(det(u,v,p)<0) for u,v in edges(t))
def norm(a,b):
 o,p,r=a
 c,d,e=b
 J=det(o,p,r)
 return max((abs((d[k]-c[k])*(r[1]-o[1])-(e[k]-c[k])*(p[1]-o[1]))+
             abs((e[k]-c[k])*(p[0]-o[0])-(d[k]-c[k])*(r[0]-o[0])))/J for k in range(2))
def stretch(L):return max(max(norm(a,b),norm(b,a))for a,b in L)
def patch(cell,parts):
 x,y=cell;y=F(y,parts)
 return [(x,y),(x+1,y),(x+1,y+F(1,parts)),(x,y+F(1,parts))]
def initial(A,start):
 a,b,c,d=A[start:]+A[:start]
 return [(p,p)for p in ((a,b,c),(c,d,a))]
def insert(L,s,t):
 new=[];hits=0
 for a,b in L:
  m=inside(a,s);n=inside(b,t)
  if min(m)<0 and min(n)<0:new.append((a,b));continue
  if m!=n or min(m)<0 or m.count(0)>1:return
  hits+=1
  for ((c,d),(e,f)),ok in zip(zip(edges(a),edges(b)),m):
   if ok:new.append(((c,d,s),(e,f,t)))
 if hits and len(new)==len(L)+2:return new
def templates(cell,parts,targets,p,cap):
 A=patch(cell,parts);x,y=A[0];n=1<<p
 P=[(x+F(k,n),y+F(j,n*parts))for k,j in product(range(1,n),repeat=2)]
 if len(P)<len(targets):return
 def find(L,path,others):
  if not others:
   yield path,L;return
  for q in others:
   for s in sorted(P,key=lambda t:max(abs(a-b)for a,b in zip(t,q))):
    M=insert(L,s,q)
    if M and stretch(M)<=cap:
     yield from find(M,path+[(s,q)],[t for t in others if t!=q])
 # Interior first landmark may be in any location, not necessarily on a diagonal.
 for target in targets:
  for src in sorted(P,key=lambda t:max(abs(a-b)for a,b in zip(t,target))):
   L=[((a,b,src),(a,b,target))for a,b in edges(A)]
   if stretch(L)<=cap:
    for path,M in find(L,[(src,target)],[t for t in targets if t!=target]):
     yield dict(cell=cell,landmarks=path,tri=M,stretch=stretch(M))
def compilemap(Q,parts,b,cap=16,limit=3):
 groups={}
 for x,y in Q:
  assert 0<x<2 and 0<y<1 and x!=1 and (y*parts).denominator!=1
  groups.setdefault((int(x),int(y*parts)),[]).append((x,y))
 for p in range(1,limit+1):
  plans=[]
  for cell,targets in groups.items():
   T=next(templates(cell,parts,targets,p,cap),None)
   if not T:break
   plans.append(T)
  else:
   obj=dict(p=p,b=b,parts=parts,patches=plans,stretch=max(t['stretch']for t in plans))
   obj['head']=encode(obj)
   return obj
def encode(A):
 def word(x,n):
  u=int(x);assert x==u and 0<=u<2**n
  return format(u,'0%db'%n)
 # 2-bit schema, y split flag, p, b, number of insertions.
 b=A['b'];p=A['p'];m=A['parts']
 a='01'+word(m-1,1)+word(p,2)+word(b,4)+word(sum(len(t['landmarks'])for t in A['patches']),4)
 for tile in A['patches']:
  i,j=tile['cell']
  for (s,t),(x,y)in tile['landmarks']:
   a+=word(i,1)+word(j,m-1) if m==2 else word(i,1)
   a+=word((s-i)*2**p,p)+word((m*t-j)*2**p,p)
   a+=word((x-i)*2**b,b)+word(y*2**b,b)
 return a
def main():
 P=read('Results32.json')[0]['xy'];A=read('Cover32.json')[-1]['queries'];out=[]
 for i,qs in enumerate((P,A)):
  obj=compilemap(qs,2,3+i)
  assert obj
  print(i,obj['p'],obj['stretch'],len(obj['head']),[t['landmarks']for t in obj['patches']])
  out.append(obj)
 write('Maps32.json',out)
if __name__=='__main__':main()
