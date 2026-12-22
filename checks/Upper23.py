"""Tensor certificates for arbitrary legal histories with free exact W and old XYZ.
All reported bounds are uniform, including when no source reaches an extremal box."""
from Cases22 import *
from Finite22 import inverse
from functools import lru_cache
U7=[1,4390,16384,32768,49152,61146,65535]
U6=[1117,9598,24287,41249,55938,64419]
BASE=[167,3835,11345,21416,32768,44120,54191]
PLANS={'old14':(14,30208,35328),'paired14':(14,30541,34995),'six12':(12,30541,34995),
       'trim13':(13,31457,35062),'skew13':(13,32113,35062),'edge13':(13,32702,35062)}
def mm(A,B):return [[mvec(r,t)for t in zip(*B)]for r in A]
def nodes(name):
 n,a,b=PLANS[name]
 if name=='old14':return [(x,y)for y in [a,b]for x in BASE]
 return [(x,a)for x in (U7 if n>=13 else U6)]+[(x,b)for x in (U7 if n==14 else U6)]
def vchart(C,K):
 out=[]
 for box,T in C.g['charts']:
  A=[]
  for part in T[0]:
   row=[F(0)]*19
   for i,r in part:row[i%19]+=r
   s=sum(row);A.append([t/s for t in row])
  out.append(mm(A,K))
 return out
def split(T):
 n=len(T)-1;x=T;L=[];R=[]
 for k in range(n,-1,-1):
  L.append([y<<k for y in x[0]]);R.append([y<<k for y in x[-1]])
  x=[[a+b for a,b in zip(p,q)]for p,q in zip(x,x[1:])]
 return L,R[::-1]
def fine(M,depth):
 c=lcm(*(x.denominator for t in M for r in t for x in r))
 A=[[[int(x*c)for x in r]for r in T]for T in M]
 for d in range(depth):
  A=[p for q in A for p in split(q)]
  c<<=len(A[0])-1
 return c,list(set(tuple(r)for t in A for r in t))
def rule(C,K,name):
 N,a,b=PLANS[name];q=nodes(name)
 assert all(0<i<65536 and 0<j<65536 and [i,j]not in C.menu for i,j in q)
 assert len(set(q))==N
 # Interpolate degree 6 in u and the two kernel functions in v.
 A=inverse(rows(C.j['G'][3],BASE if name=='old14'else U7))
 T=inverse(rows(C.j['G'][3],U6)+[[F(k==3)for k in range(7)]])
 R=mm(K,inverse(mm(rows(C.j['G'][4],[a,b]),K)))
 n=max(range(19),key=lambda j:abs(R[j][1]))
 p,r=R[n]
 assert r
 V=vchart(C,R)
 B=[u+v+[v[-1]*x*p/r for x in A[3]] for u,v in zip(A,T)]
 return B,V,R,n
def run(C,K,name,depth=4):
 N=PLANS[name][0]
 B,V,R,n=rule(C,K,name)
 h,U=fine([B],depth);d,Y=fine(V,depth)
 ub0=ub1=l1=0
 # Compare a combined cost at the SAME tensor Bernstein coefficient.
 # A missing W*(P-Q) control triplet has diameter <=1.691*tau nm.
 # Each observed numerator has diameter <=1.732051 nm.
 sc=R[n][1];sx=sc.denominator;sz=abs(sc.numerator)
 if N==12:
  # controls in columns 7,13 carry the two unknown central coefficients
  L,TV=fine(vchart(C,K),depth)
  # same order not needed for independent bound on term involving control diameter
  kappa=F(max(abs(x)+abs(y)for x,y in TV),L)
  sx=kappa.numerator;sz=kappa.denominator
 elif N==14:sz=1
 for u in U:
  A=u[:7];C6=u[7:13];H=u[13];X=u[14:]
  e=sum(map(abs,A));f=sum(map(abs,C6))
  for x,y in Y:
   if N==14:gain=(abs(x)+abs(y))*e;rest=0
   if N==13:gain=sum(abs(x*v-y*w)for v,w in zip(A,X))+abs(y)*f;rest=abs(y*H)*sx
   if N==12:gain=(abs(x)+abs(y))*f;rest=abs(H)*sx*d
   l1=max(l1,gain)
   h0=1691000*rest
   h1=h0*C.M+1732051*gain*sz
   ub0=max(ub0,h0);ub1=max(ub1,h1)
 wm=min(F(l,C.j['wscale'])for l,_,_ in C.j['w'])
 z=d*h*10**6*sz*wm
 return [F(ub0*C.M,z),F(ub1,z)],F(l1,h*d),n
def up(x):
 a,b=divmod(-((-x*10**8)//1),10**8);return str(a)+'.'+str(b).zfill(8)
def main():
 T=[];P1={}
 for meta in META:
  C=Case(meta);M=C.M;N,rs,J=kernels(C);K=list(zip(N[7],N[13]))
  assert F(1691,1000)**2>F(5,4)*(F(6,5)*max(F(63,50),F(5000,3969)))**2
  assert F(1732051,10**6)**2>3
  assert len(echelon(rows(C.j['G'][3],BASE))[0])==7
  assert len(echelon(rows(C.j['G'][4],C.Y+[30208,35328]))[0])==19
  s,Z=fine(vchart(C,K),4)
  m=min(F(l,C.j['wscale'])for l,_,_ in C.j['w'])
  D=F(1691,1000)*M*max(abs(x)+abs(y)for x,y in Z)/(s*m)
  P1[str(M)]={'prior_ceiling_nm':up(D)}
  for key in PLANS:
   b,g,n=run(C,K,key)
   r=dict(tau_nm=M,plan=key,points=len(nodes(key)),ideal_nm=float(up(b[0])),rounded_nm=float(up(b[1])),gain=float(g),extra_column=n if len(nodes(key))==13 else '')
   T.append(r)
   P1[str(M)][key]=dict(ideal=up(b[0]),rounded=up(b[1]),points=nodes(key),extra_column=r['extra_column'])
   print(r,flush=True)
 save('Plan-23.json',P1);csvout('Upper-23.csv',T)
if __name__=='__main__':main()
