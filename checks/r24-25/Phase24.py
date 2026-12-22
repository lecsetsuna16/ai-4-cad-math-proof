"""Adversarial finite-address proof. Only offline evidence, never a query policy."""
from Grid24 import *
from Opposite20 import tensor
from Cases22 import halves
G=F(1,10**7);R=F(49,100);E=F(24,10**8)
def productnet(c,X,W,span):
 # work entirely in nm; chart extraction supplied by the public previous release
 PUB=load('Public-20.json.gz');j=PUB['jobs'][get('Frames-24.json')[str(c.M)]['id']]
 table=PUB['geo'][j['geom']]['charts'][span][1]
 for i,row in enumerate(table):
  for k,r in enumerate(row):
   assert all(b//19==i for b,t in r)
   tot=sum(x for b,x in r)
   assert c.C[span][k]==[sum(F(x,tot)for b,x in r if b%19==l)for l in range(19)]
   assert tot==sum(t for b,t in table[0][0])*comb(6,i)*comb(10,k)
 return tensor(table,X,W,c.Q,c.D)
def polypow(b,a,h):
 # Bernstein coefficients on [a,a+h] -> powers in global coordinate
 n=len(b)-1
 p=[F(0)]*(n+1)
 for i,x in enumerate(b):
  for j in range(i+1):
   for k in range(n-i+1):
    p[j+k]+=x*comb(n,i)*comb(i,j)*comb(n-i,k)*(-a)**(i-j)*(a+h)**(n-i-k)*(-1)**k/h**n
 return p
def gridsum(A,n,l,r):
 w,d=scale(A);z=[a*n**(len(w)-1-i)for i,a in enumerate(w)]
 return F(sum(abs(poly(z,k))for k in range(l,r+1)),d*n**(len(w)-1))
def details(c,b):
 W=[F(row[0],10**17)for row in b['poles']]
 X=[[q+F(t,10**9)for q,t in zip(line,p[1:])]for line,p in zip(c.Q,b['poles'])]
 assert min(W)>0 and max(W)==1
 assert all(l<w<=h and(w<h or w==1)for w,l,h in zip(W,c.lo,c.hi))
 assert get('Frames-24.json')[str(c.M)]['D']==0
 assert any(max(w for w,x in zip(W,c.D)if x==r)-min(w for w,x in zip(W,c.D)if x==r)>r/(1<<30)for r in set(c.D))
 return X,W
def phase(b):
 M=b['summary']['tau_nm'];c=Frame(M).norm()
 X,W=details(c,b)
 v0=F(44,100)if M==5000 else F(425,1000)
 ax,ay=(F(30,100),F(954,1000))if M==5000 else (F(27,100),F(963,1000))
 U=[F(i,1000)for i in (1000,-1825,2204,-1787,954,-316,55)]
 rho=F(-43,100)if M==5000 else F(-465,1000)
 Y=[rho*a+d for a,d in c.K];d=dot(c.v(v0),Y);assert d>0
 Y=[y/d for y in Y]
 A=[F(0)]*19;A[8]=F(1);H=c.v(F(21416,N));A[6]=-H[8]/H[6]
 B=[F(0)]*19;B[11]=F(1)
 if M==50000:
  H=c.v(F(49395,N));B[13]=-H[11]/H[13]
 ratio=c.w(W,0,v0)/dot(A,c.v(v0))
 for k,y in c.H:
  u,v=c.addr[k]
  e=c.value(X,W,u,v)
  assert max(abs(a-r)for a,r in zip(e,y))<F(1,100)
  # Absorb the true seam offset using exact residual bounds (not zero by assumption).
 for y in c.Y:assert dot(Y,c.v(y))==0
 def source(r,t):
  f=(t-ay*r)/ax*ratio
  return [[x+((f if i<19 else -125)*A[i%19]+40*B[i%19])/w,y+r,z]for i,((x,y,z),w)in enumerate(zip(X,W))]
 lo,hi=F(244,1000),F(260,1000)
 # All controls for both sources over the entire parameter rectangle.
 for r,t in product((-R,R),(lo,hi)):
  Z=source(r,t)
  for k,y in c.H:
   u,v=c.addr[k];e=c.value(Z,W,u,v)
   assert max(abs(a-q)for a,q in zip(e,y))<half
  for i,(z,q)in enumerate(zip(Z,c.Q)):
   a=[abs((x-y)/s)for x,y,s in zip(z,q,c.s)]
   a[1]+=E*abs(U[i//19]*Y[i%19])/W[i]/c.s[1]
   assert max(a)<half and sum(a)<F(3,4)
 # At t=hi, one position exceeds M for every phase by projection onto
 # a fixed direction (the norm alone cannot be bounded below by vertex testing).
 Y0=c.value(source(0,hi),W,0,v0)
 for r in (-R,R):
  d=c.value(source(r,hi),W,0,v0)
  assert dot(d,Y0)>0 and dot(d,Y0)**2>M*M*dot(Y0,Y0)
 h=F(1,1024);k=F(1,2048)
 # Y motion and base y on the target rectangle.
 up=polypow(U,0,1)
 Vpower=[polypow(vec(T,Y),a,r-a)for T,a,r in zip(c.C,c.bounds,c.bounds[1:])]
 assert v0-k>0 and v0+k<c.seam
 def restrict(z,a,h):
  n=len(z)-1
  t=[sum(x*comb(i,j)*a**(i-j)*h**j for i,x in enumerate(z)if i>=j)for j in range(n+1)]
  return [sum(t[j]*F(comb(i,j),comb(n,j))for j in range(i+1))for i in range(n+1)]
 Fu=min(restrict(up,0,h));Fv=min(restrict(Vpower[0],v0-k,2*k))
 assert min(Fu,Fv)>0
 print('amplitude',M,float(Fu),float(Fv),float(E*Fu*Fv/G),flush=True)
 assert E*Fu*Fv*F(93,100)>F(203,100)*G
 counts=[];L0=M-F(2,10**6)
 for span in range(2):
  for r,t in product((-R,R),(lo,hi)):
   Q=productnet(c,source(r,t),W,span)
   nodes=[];boxes=[]
   def walk(q,x,y,s,z,key):
    if len(nodes)>3000:raise RuntimeError('too many boxes')
    if q[0][0][0]<=0:raise ValueError
    if all(w>0 and (a*a+d*d+e*e)*L0.denominator**2<=(L0.numerator*w)**2 for row in q for w,a,d,e in row):
     nodes.append(key);return
    if t==hi and y<=h and v0-k<=s and z<=v0+k:
     assert all(w>0 and d*100>93*M*w for row in q for w,a,d,e in row)
     boxes.append(key);return
    if len(key)>55:
     print(M,r,t,float(x),float(s),key,flush=True);raise ValueError
    axis=1 if len(key)%2==0 else 0
    a,b=halves(q,axis)
    if axis:
     walk(a,x,y,s,(s+z)/2,key+'0');walk(b,x,y,(s+z)/2,z,key+'1')
    else:
     walk(a,x,(x+y)/2,s,z,key+'0');walk(b,(x+y)/2,y,s,z,key+'1')
   walk(Q,F(0),F(1),*c.bounds[span:span+2],'')
   counts.append([span,str(r),str(t),len(nodes),len(boxes)])
 # A global y lower bound on the entire box independently of pruning in walk().
 # Evaluate Y using the source with minimum phase. Tensor restriction via two
 # univariate Bernstein transforms, all exact.
 def cut(q):
  vtx=[ [F(d)-F(93*M,100)*w for w,a,d,e in row]for row in q]
  H=[restrict(polypow(r,0,c.seam),v0-k,2*k)for r in vtx]
  return all(min(restrict(polypow(r,0,1),0,h))>0 for r in zip(*H))
 assert cut(productnet(c,source(-R,lo),W,0))
 # Depth-independent static bound for fixed query locations chosen BEFORE the old history.
 def netmax(ctrl):
  b,t=scale(ctrl);rows=[b]
  for _ in range(6):
   a=[]
   for row in rows:
    p=[];q=[]
    for i in range(len(row)-1,-1,-1):
     p.append(row[0]<<i);q.append(row[-1]<<i)
     row=[x+y for x,y in zip(row,row[1:])]
    a.extend([p,q[::-1]])
   rows=a;t<<=len(ctrl)-1
  return F(max(abs(a)for b in rows for a in b),t)
 sup=netmax(U)*max(netmax(vec(z,Y))for z in c.C)/min(W)
 assert E*sup<1
 before=ceil((2*R)/(E*sup))
 print('universal static lower',M,float(sup),before,flush=True)
 costs={}
 for p in [13,14,15,16]:
  n=2**p
  a=gridsum(up,n,0,n)
  b=gridsum(Vpower[0],n,0,n//2-1)+gridsum(Vpower[1],n,n//2,n)
  mass=E*a*b/min(W)
  costs[p]=dict(phase_mass_ceiling=-((-mass*10**9)//1)/10**9,obstruction=mass<2*R,
      certified_gamma_at_p_nm_below=str(min(G,F(2*R*G,mass))),also_1e9=mass<200*R)
  print(M,p,costs[p],flush=True)
 return dict(M=M,sup_ceiling=-((-sup*10**9)//1)/10**9,prehistory_lower=before,certificates=counts,Fu=float(Fu),Fv=float(Fv),costs=costs)
if __name__=='__main__':
 write('Phase-24.json',[phase(a)for a in get('Cubes-23.json')[:2]])
