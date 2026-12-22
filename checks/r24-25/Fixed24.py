"""Lower bound even for a static set chosen AFTER the free history.
Only two controls in the nullspace are varied, one per axis."""
from Phase24 import *
def splitctrl(Z):
 lo=[];hi=[]
 while Z:
  lo.append(Z[0]);hi.append(Z[-1]);Z=[(a+b)/2 for a,b in zip(Z,Z[1:])]
 return lo,hi[::-1]
def check(b):
 M=b['summary']['tau_nm'];c=Frame(M).norm();X,W=details(c,b)
 h=F(1,10000);Y=14 if M==5000 else 36
 v0=F(44,100)if M==5000 else F(425,1000)
 k=[x for x,y in c.K]
 for v in c.Y:assert dot(k,c.v(v))==0
 for i,(a,q) in enumerate(zip(X,c.Q)):
  res=[(abs(x-y)+p*abs(k[i%19])/W[i])/s for x,y,p,s in zip(a,q,[2,Y,0],c.s)]
  assert max(res)<half and sum(res)<F(3,4)
 for q,r in c.H:assert list(map(round,c.value(X,W,*c.addr[q])))==r
 u=F(1,N)
 z=c.value(X,W,u,v0);la=c.k(v0)[0]/c.w(W,u,v0)
 assert z[0]>0 and la>0 and z[1]>0 and z[0]**2+(z[1]+la*Y)**2+z[2]**2>(M+h)**2
 def stable(T,ctrl,depth):
  a=min(ctrl);b=max(ctrl);K=max(abs(a),abs(b))/c.m
  if K>=F(1,10)or depth<3:
   assert depth<32
  else:
   full=M-F(21,100)
   away=M-h-K*(Y+1)
   assert (Y+1)**2>Y*Y+4
   def small(t):
    return all(w>0 and (x*x+y*y+z*z)*t.denominator**2<=(t.numerator*w)**2 for R in T for w,x,y,z in R)
   if small(full):
    if small(away):
     return (1,None)
    dx=min(F(r[1],r[0])for row in T for r in row)
    ux=max(F(r[1],r[0])for row in T for r in row)
    # d_x*k/W lower bound using W<=1, same signs. The + x*k^2/W^2 term is nonnegative.
    alpha=max(min(a*dx,a*ux,b*dx,b*ux)/M,F(0))
    if alpha>(F(47,10000)if M==5000 else F(15,10000)):
     return (1,alpha)
  if depth>24:
   raise ValueError((float(a),float(b),depth))
  v=halves(T,1);R=splitctrl(ctrl)
  pairs=[stable(v[i],R[i],depth+1)for i in range(2)]
  return sum(n for n,y in pairs),min((y for n,y in pairs if y),default=None)
 counts=[]
 for s in (0,1):
  counts.append(stable(productnet(c,X,W,s),[t[0]for t in c.F[s]],0))
 alpha=min(y for n,y in counts if y);floor=int(alpha*10**6)
 assert alpha>F(floor,10**6)
 m=F(floor,10**6)//G
 print(M,'alpha>=',floor,'/1e6','leaves',[n for n,y in counts],'static at 1e-7',m,flush=True)
 return dict(M=M,max_x=2,max_y=Y,leaves=[n for n,y in counts],alpha_millionth=floor,min_fixed_at_1e7=m,branching_upper=2*(ceil(Y/10)+1))
if __name__=='__main__':write('Fixed-24.json',[check(x)for x in get('Cubes-23.json')[:2]])
