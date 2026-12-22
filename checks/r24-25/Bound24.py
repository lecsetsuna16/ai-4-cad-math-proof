"""Rational constants for the all-history theorem and the initial coarse proof."""
from Grid24 import *
def lebesgue(points,n):
 # On each small dyadic interval recover Bernstein coefficients of all cardinal polynomials.
 z=[F(i,n)for i in range(n+1)]
 A=inv([bern(n,x)for x in z])
 T=mm(A,[lag(points,x)for x in z]);assert len(T[0])==n+1
 def upper(R):
  y=R
  for _ in range(5):
   h=[]
   for t in y:
    u=[];v=[]
    while t:
     u.append(t[0]);v.append(t[-1])
     t=[[(a+b)/2 for a,b in zip(x,z)]for x,z in zip(t,t[1:])]
    h.extend([u,v[::-1]])
   y=h
  return max(sum(map(abs,a))for t in y for a in t)
 return upper([T]),upper([[[n*(b-a)for a,b in zip(x,y)]for x,y in zip(T,T[1:])]])
def old_bound(c):
 assert 10*pad*L<6 and 9+24*10+8<322
 sets=[(28,31),(33,36)]
 D=[ceil(sum(abs(t)for row in inv([c.k(F(i,64))for i in pair])for t in row))for pair in sets]
 assert D==[345,329]
 B={}
 for b,g in [(569,F(1,4)),(600,F(1,10**7))]:
  X=max(345*77*L*F(L,12)**d*pad**(d-16)/(2**b*c.m) for d in (6,10))
  assert 3*X**2<g*g
  B[b]=[3*77*b,34+b,float(X)]
 return B
def norm31(c):
 R=[]
 for side in range(2):
  A,B=grids(side)
  assert len(set(A+B))==62 and set(A+B).isdisjoint(c.Y)
  assert all(c.bounds[side]<t<c.bounds[side+1]for t in A+B)
  rho=max(sum(map(abs,lag(nodes,t)))for t in c.Y if (t>=half)==side for nodes in(A,B))
  assert rho<4
  # Rigorous fixed-point outward enclosures for any choice of one line from each pool.
  d=1<<80
  Z={t:[int(x*d//1)for x in c.k(t)]for t in A+B}
  def bound(a,b,c,e):
   return F((abs(a)+abs(b)+abs(c)+abs(e)+4)*d,abs(a*e-b*c)-abs(a)-abs(b)-abs(c)-abs(e)-2)
  z=[bound(*Z[x],*Z[y])for x in A for y in B]
  assert min(z)>0
  R.append([float(rho),ceil(max(z))])
 return R
def vertical(c):
 # On each half v interval remove the old 8 or 9 exact roots. On the left
 # use a rational bound on the remaining quadratic pair's determinant quotient.
 out=[]
 for side in [0,1]:
  Y=[y for y in c.Y if (y>=half)==side];D=10-len(Y)
  assert D==2-side
  endpoints=[F(0),half-pad] if side==0 else [half,F(1)]
  T=[F(side,2)+F(i+1,12)for i in range(D+1)]
  M=solve([[t**j for j in range(D+1)]for t in T],
          [[z/prod(t-y for y in Y)for z in c.k(t)]for t in T])
  # Identity holds by the distinct interpolation nodes and old roots.
  assert len(set(T+Y))==11 and all(endpoints[0]<t<endpoints[1]for t in T)
  x,y=map(list,zip(*M))
  div=lambda t:(half-t if not side else 1)
  if D==2:
   x0,x1,x2=x;y0,y1,y2=y
   def det(a,b):return x0*y1-x1*y0+(x0*y2-x2*y0)*(a+b)+(x1*y2-x2*y1)*a*b
   # q(t) = q(1/2)+(t-1/2)(q1+q2(t+1/2)); t <= 1/2-pad.
   R=max(abs(poly(p,half))/pad+max(abs(p[1]+p[2]*(t+half))for t in endpoints) for p in(x,y))
  else:
   def det(a,b):return x[0]*y[1]-x[1]*y[0]
   R=max(abs(poly(p,t))for t in endpoints for p in (x,y))
  T0=[det(a,b)/(div(a)*div(b))for a,b in product(endpoints,repeat=2)]
  assert min(T0)>0 or max(T0)<0
  d=min(map(abs,T0))
  Y=sorted(Y+([half]if not side else []))
  eta=F(1,1<<21)
  # Minimum of |prod| away from roots on a gap is at one of its shortened endpoints.
  low=min(abs(prod(t-y for y in Y))for a,b in zip(Y,Y[1:])for t in [a+eta,b-eta])
  assert all(b-a>2*eta for a,b in zip(Y,Y[1:]))
  invsum=ceil(4*R/(low*d*eta))
  out.append(dict(quot_bound=ceil(R),det_floor=int(d),product_lower=str(low),inverse_bound=invsum))
 return out
def powers(X,margin):
 b=1
 while 3*(X*L)**2>=(margin*(1<<b))**2:b+=1
 return max(b,50)
def run():
 g12=lebesgue([F(x,N) for x in G12],12)
 g20=lebesgue([F(x,N) for x in G20],20)
 grid=lebesgue([F(x,N)for x in oldU],6)[0]
 print('Lagrange sup and derivative',tuple(map(float,g12)),tuple(map(float,g20)),float(grid))
 assert grid<4 and g12[0]<4 and g20[0]<4 and g12[1]<1000 and g20[1]<2500
 assert F(1000,2)/F(64,100)+F(12*2,1)/F(64,100)**2<1024
 assert F(2500,2)/F(4,5)+F(10*2,1)/F(4,5)**2<2048
 constants={};rows0=[]
 for M in (5000,50000):
  c=Frame(M).norm()
  gaps=[max(r[k]for _,r in c.H)-min(r[k]for _,r in c.H)for k in range(3)]
  assert min(gaps)-1>=966
  B=old_bound(c);U=norm31(c);V=vertical(c)
  # G >= 45 on U by true two-endpoint spread and 3 nm error on their difference.
  assert 300*F(4,5)**2/4-3>=45
  assert F(45,14)-F(1,2)>F(3,2)
  assert (F(1,7)-F(4,45))/1024>F(1,1<<15)*F(101,100)
  # G >= 19 on V. Only one possible endpoint shifts at the true chart change.
  assert F(966-600,16)-L*pad-3>19
  assert (F(1,4)-F(2,19))/2048*F(19,1000)>F(1,1<<21)+2*F(1,1<<50)
  assert F(99,100)*(F(1,7)-F(4,45))/1024>F(1,1<<15)+2*F(1,1<<50)
  ru=F(2**6,factorial(6))*(1<<15)**6
  A=ru*max(z[1]for z in U)/c.m;E=4*max(z['inverse_bound']for z in V)/c.m
  print(M,gaps,U,V,'amplification',float(A),float(E))
  constants[str(M)]=dict(old=B,u_pair=U,v_pair=V,spread=gaps,u_amplification=str(A),v_amplification=str(E),
     lebesgue_bounds=[list(map(ceil,g12)),list(map(ceil,g20)),ceil(grid)])
  for G in [F(1,10**7),F(1,4)]:
   for policy,d in [('promise',2*G),('review',G)]:
    p=powers(max(A,E),d)
    b=14+42*p
    rows0.append(dict(tau_nm=M,gamma_nm=G,contract=policy,p=p,adaptive=b,rounds=p+1,
       upper_one_axis_nm=float(max(A,E)*L/2**p),full_address_bits=2*p*b,reply_bits=84*b))
    print(rows0[-1])
 write('Proof-24.json',constants);table('Depth-24.csv',rows0)
if __name__=='__main__':run()
