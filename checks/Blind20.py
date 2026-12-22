from Gate20 import Gate,Z
from Select20 import *
class Blind(Select):
 def __init__(self,j,g,ph):
  super().__init__(j,g,ph)
  self.f=Gate(j,g) if j['D'] and len(set(row[1] for row in j['w']))<=4 else None
  self.seen=[]
  if self.f:
   w=self.w=np.asarray(j['w'],float)[:,1]
   self.tau=j['t']*1000
   self.S=ph/(ph@w)[:,None]
   self.V=(self.x[None,:,:]-(self.A@self.x)[:,None,:])*self.S[:,:,None]*1e6/self.tau
   # Local refinement is tried where the public unconditioned bound is within 25% of the threshold.
   if self.score_bound().max()>1.25:self.f=None
 def add(self,k,reply):
  super().add(k,reply)
  if self.f:
   assert self.f.add(self.addr[k],reply)
   self.seen.append((k,np.asarray(reply)/self.tau))
 def score_bound(self):
  f=self.f
  endpoints=list(product(*[sorted({l/Z,h/Z})for l,h in zip(f.L,f.H)]))
  W=np.asarray(endpoints)[:,f.group]
  H=self.S@W.T
  U=np.einsum('ijc,kj->ikc',self.V,W-self.w)
  def bound(v,p):
   z,y,x=np.sort(abs(v),axis=2).transpose(2,0,1)
   return (5*.378**2*p*p+.756*p*(2*x+y)+x*x+y*y+z*z)/H**2
  ans=bound(U,H).max(1)
  for k,r in self.seen:
   c=U[k]-H[k,:,None]*r
   for lam in (.0625,.125,.25,.375,.50,.625,.75,.875,1.):
    p=abs(self.S-lam*self.S[k])@W.T
    ans=np.minimum(ans,bound(U-lam*c,p).max(1))
  return np.sqrt(ans)
 def pick(self,rule='A'):
  if rule=='C' and self.f:
   return tiechoose(self.score_bound(),self.used),'envelope'
  return super().pick(rule)
