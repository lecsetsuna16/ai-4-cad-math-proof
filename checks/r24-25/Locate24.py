"""A finite-cost crossing locator. All actions use only the free data and
rounded replies. The carrier half-integers are fixed by the nm protocol."""
from Verdict24 import *
def pathplan(P,i):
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
  n=7 if U else 2
  levels=[(a+g*F(2*j+1,2*n))//1 for j in range(n)]
  assert a+F(3,2)<levels[0]+half and b-F(3,2)>levels[-1]+half
  return dict(at=at,bands=[[x,y,k]for k in levels])
 if G>=300:
  # Both pools have a usable line. Prefer the most stable available pair.
  A,B=[[v for v in pool if abs(P.pred((q[0],v))[i]-P.pred((t[0],v))[i])>=45]for pool in grids(q[1]>=half)]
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
def locate(P,S,depth):
 plans=[pathplan(P,i) for i in range(3)]
 for d in range(1,depth+1):
  for J in plans:
   for line in J['lines']:
    for B in line['bands']:
     x,y,k=B;l,r=sorted((x,y));m=F((l*(1<<d))//1+1,1<<d)
     if m>=r:continue
     assert m+F(1,1<<d)>=r
     q=(m,line['at'])if J['kind']=='u' else (line['at'],m)
     code=S.ask(q,'cut',d+1)
     B[int(code[J['axis']]>k)]=m
 return plans
def ceilF(x):return F(-((-x*10**28)//1),10**28)
def estimate(P,plan):
 c=P.c;i=plan['axis'];horizontal=plan['kind']=='u';terms=[]
 def at(a,b,threshold,t):
  q=(a,t)if horizontal else(t,a)
  # The shared value at low-side endpoint a is in [k+.5-Lh,k+.5].
  h=abs(a-b);center=threshold+half-L*h/2
  d=10**50
  y=F(round((center-P.pred(q)[i])*c.w(P.W,*q)*d),d)
  return y,L*h/2+F(1,d)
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
def estimate_all(P,plans,gamma,contract):
 B=[estimate(P,J)for J in plans]
 z=join0(P.S.A,zip(*(b[0]for b in B)))
 rad=[b[1]for b in B]
 # The separate all-history proof at the requested depth can improve the
 # Bernstein control-norm enclosure, especially on the v case.
 d=get('Proof-24.json')[str(P.c.M)]
 for i,J in enumerate(plans):
  e=max(abs(x-y)for t in J['lines']for x,y,k in t['bands'])
  dx=F(d[J['kind']+'_amplification'])
  if e<=F(1,1<<50):
   # Coherent estimator rounding (before and after the transverse inverse).
   extra=F(1,10**35)*(max(z[1] for z in d['u_pair']) if J['kind']=='u'else 4)/P.c.m
   rad[i]=min(rad[i],dx*(L*e/2+F(1,10**50))+extra)
 return verdict(P,z,rad,gamma,contract)
