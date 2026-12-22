"""Improved dyadic policy. The initial 14 answers are paid. No source imports."""
from Uniform25 import pools
from Verdict24 import *
class Early(Exception):pass
def pathplan(P,i,bounds):
 c=P.c
 def spread(T):
  w=[(P.old[q][i],q)for q in T]
  return max(w)[0]-min(w)[0],min(w)[1],max(w)[1]
 G,q,t=max(spread([(u,v)for u in c.X])for v in c.Y)
 def line(U,at,l,r):
  nodes=G12 if U else G20
  def value(z):
   x=l+(r-l)*F(z,N);q=(x,at)if U else(at,x)
   return P.pred(q)[i],x
  R=list(map(value,nodes))
  if U:R.extend([(P.pred((k,at))[i],k)for k in (q[0],t[0])])
  a,x=min(R);b,y=max(R);g=b-a
  assert g>=(45 if U else 19)
  if U:
   assert g>=F(bounds['spread'])
   for z,w in R:
    if abs(z)>c.M+F(3,2):raise Early((w,at,i))
   levels=[(a+2+(g-4)*j/6)//1 for j in range(7)]
   assert a+F(3,2)<levels[0]+half and levels[-1]+half<=b-F(3,2)
   return dict(at=at,bands=[[x,y,k]for k in levels])
  n=2
  levels=[(a+g*F(2*j+1,2*n))//1 for j in range(n)]
  assert a+F(3,2)<levels[0]+half and b-F(3,2)>levels[-1]+half
  return dict(at=at,bands=[[x,y,k]for k in levels])
 if G>=300:
  # Both pools have a usable line. Prefer the most stable available pair.
  A,B=[[v for v in pool if abs(P.pred((q[0],v))[i]-P.pred((t[0],v))[i])>=F(bounds['spread'])]for pool in pools(q[1]>=half)]
  assert A and B
  def score(pair):
   (a,b),(x,y)=[[int(w*2**60)for w in c.k(s)]for s in pair]
   return F(abs(a*y-b*x),max(1,abs(a)+abs(b)+abs(x)+abs(y)))
  V=max(product(A,B),key=score)
  return dict(axis=i,kind='u',lines=[line(True,v,F(1,N),1-F(1,N))for v in V])
 lines=[]
 for u in map(lambda x:F(x,N),oldU):
  g,l,r=max((abs(P.old[(u,x)][i]-P.old[(u,y)][i]),x,y)for x,y in zip(c.Y,c.Y[1:]))
  assert g>=F(366,16)
  if r==half:r-=pad
  lines.append(line(False,u,l,r))
 return dict(axis=i,kind='v',lines=lines)

def ceilF(x):return F(-((-x*10**28)//1),10**28)
def estimate(P,plan,lip):
 c=P.c;i=plan['axis'];horizontal=plan['kind']=='u';terms=[]
 def at(a,b,threshold,t):
  q=(a,t)if horizontal else(t,a)
  # The shared value at low-side endpoint a is in [k+.5-Lh,k+.5].
  h=abs(a-b);center=threshold+half-lip*h/2
  d=10**50
  y=F(round((center-P.pred(q)[i])*c.w(P.W,*q)*d),d)
  return y,lip*h/2+F(1,d)
 for line in plan['lines']:
  B=line['bands'];t=line['at']
  M=[bern(6,x[0])if horizontal else c.k(x[0])for x in B]
  assert len(set(x[0]for x in B))==len(B)
  I=inv(M)
  V=I if horizontal else mm(c.K,I)
  vals,err=zip(*(at(*s,t)for s in B))
  y=vec(V,vals);e=[dot(map(abs,r),err)for r in V]
  terms.append((y,e))
 # After interpolation on each individual line, propagate to the other axis.
 G=inv([c.k(line['at'])if horizontal else bern(6,line['at'])for line in plan['lines']])
 Z=mm(c.K,G)if horizontal else G
 b=max(max(row)for row in mm([list(map(abs,r))for r in Z],[a[1]for a in terms]))
 # Control rounding to prevent denominator explosion. Z-amplification also paid.
 m=10**35;cost=max(sum(map(abs,z))for z in Z)
 A=mm(Z,[[F(round(v*m),m)for v in a[0]]for a in terms])
 if horizontal:A=list(zip(*A))
 return [x for row in A for x in row],ceilF((b+cost/m)/c.m)

def conditional(c,J,B,depth):
 # Each horizontal line solves a 7x7 interpolation. Use the realised
 # control norm for a stopping certificate before the uniform depth.
 if J['kind']=='v':
  return F(B['V_upper']*L,2**depth)+F(1,10**13)
 Z=mm(c.K,inv([c.k(z['at'])for z in J['lines']]))
 d=max(sum(map(abs,r))for r in Z)
 w=0
 for z in J['lines']:
  xs=[x for x,y,k in z['bands']]
  if len(set(xs))<7:return None
  q=max(sum(map(abs,r))for r in inv([bern(6,x)for x in xs]))
  w=max(w,q*(F(B['lip'],2**depth)+F(2,10**50)))
 return (w+F(2,10**35))*d/c.m
def solve25(P,S,depth,gamma,policy,early=True):
 B=get('Constants-25.json')[str(P.c.M)]['limits']
 try:plans=[pathplan(P,i,B)for i in range(3)]
 except Early as e:return dict(label='fail',direct=e.args[0])
 finish=[None]*3
 for d in range(1,depth+1):
  for J in plans:
   a=J['axis']
   if finish[a]:continue
   for line in J['lines']:
    for band in line['bands']:
     x,y,k=band;l,h=sorted((x,y));m=F((l*(1<<d))//1+1,1<<d)
     if m>=h:continue
     assert m+F(1,1<<d)>=h
     q=(m,line['at'])if J['kind']=='u'else(line['at'],m)
     r=S.ask(q,'threshold',d+1);band[int(r[a]>k)]=m
   need=32 if J['kind']=='u'else 50
   if early and d>=need and d%2==0:
    assert all(abs(x-y)<=F(1,1<<d)for t in J['lines']for x,y,k in t['bands'])
    D=conditional(P.c,J,B,d)
    if D and 3*D*D<(gamma*(2 if policy=='promise'else 1))**2:finish[a]=d
   if d==depth:finish[a]=d
  if all(finish):break
 result=[];radius=[]
 for J in plans:
  i=J['axis'];u=J['kind']=='u';d=finish[i]
  L0=B['lip'] if u else L
  assert all(abs(x-y)<=F(1,1<<d)for t in J['lines']for x,y,k in t['bands'])
  y,v=estimate(P,J,L0)
  sup=(B['U_upper']if u else B['V_upper'])*F(L0,2**d)+F(1,10**13)
  if u and d<50:sup=2*v
  result.append(y);radius.append(min(v,sup/2))
 z=join0(P.S.A,zip(*result))
 return dict(depths=finish,brackets=plans,**verdict(P,z,radius,gamma,policy))
