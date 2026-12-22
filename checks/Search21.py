"""Search from visible packets and a legal prefix. Numerical LP results are proposals only."""
from Select20 import Select,np,phi
from Ray21 import Verify,R,S,K,fmt
from itertools import product
from scipy.optimize import linprog
import scipy.sparse as sp
ks=np.array(list(map(float,K)))
MARGIN=1.-1/65536
FACETS=np.vstack([np.eye(3),-np.eye(3),list(product([-1.,1.],repeat=3))])/ks
LIMITS=np.array([2.]*6+[3.]*8)*MARGIN
def lp(c,L=None,b=None,E=None,y=None,box=(None,None)):
 return linprog(c,A_ub=L,b_ub=b,A_eq=E,b_eq=y,bounds=box,method='highs-ds',
  options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
def snap(p):return np.rint(p*S).astype('int64')
def intersect(qq,yy):
 if len(yy)==0:return None,None
 s=np.maximum(1e-20,np.max(abs(qq),axis=1))
 ix=(s>1.e-18)|(abs(yy)>1.e-14)
 return qq[ix]/s[ix,None],yy[ix]/s[ix]
class Search:
 def __init__(self,j,g,ph,hist):
  self.j=j;self.g=g;self.hist=hist;self.n=n=len(j['X']);self.ver=Verify(j,g)
  gauge,d=self.ver.meta
  self.k=[i for i,_ in hist]
  self.y=np.array([a for _,a in hist],float).reshape(-1,3)/self.ver.M
  l,w,h=np.asarray(j['w'],float).T
  self.A=ph*w/(ph@w)[:,None]
  x=np.asarray(j['X'],float)*1000/(j['unit']*j['t'])
  self.V=x[None,:,:]-(self.A@x)[:,None,:]
  groups={}
  sizes=[];cols=[]
  for i,q in enumerate(w):
   if i==gauge or j['D'] and q==max(w) or h[i]==l[i]:continue
   idx=q if j['D']else i
   if idx not in groups:groups[idx]=len(groups);sizes.append(i)
   cols.append((i,groups[idx]))
  self.B=B=np.zeros((n,len(groups)))
  for i,k in cols:B[i,k]=1
  self.m=len(groups)
  self.bounds=[(MARGIN*(l[i]/w[i]-1),MARGIN*(h[i]/w[i]-1))for i in sizes]
  self.L=(B[d[0]]-B[d[1]])[None] if d else None
  self.r=np.array([-2.**-28])if d else None
  self.h=np.zeros(n)
  if d:self.h[d[0]]=-2.**-28
  self.fac=sp.kron(sp.eye(n),FACETS,format='csr')
  self.lim=np.tile(LIMITS,n)
  self.cnt=0
 def anchor(self):
  p=np.zeros((self.n,3));k=self.k;h=self.h;A=self.A[k]
  if k:
   J=A*(1+h)
   y=self.y*J.sum(1)[:,None]-np.einsum('ki,kij,i->kj',A,self.V[k],h)
   p=np.linalg.lstsq(J,y,rcond=1e-11)[0]
   if (p@FACETS.T>LIMITS).any():
    L=sp.hstack([self.fac,-self.lim[:,None]],format='csr')
    E=sp.hstack([sp.kron(J,np.eye(3)),np.zeros((3*len(k),1))])
    res=lp(np.r_[np.zeros(3*self.n),1],L,np.zeros(len(self.lim)),E,y.ravel(),[(None,None)]*(3*self.n)+[(0,1)])
    if not res.success:return None
    p=res.x[:-1].reshape(self.n,3)
  z=fmt((np.rint(h*R),snap(p)))
  return z if self.ver.replay(z,self.hist)and self.ver.safe(z)else None
 def setup(self,z):
  self.z=z;self.p=np.asarray(z[1],float)/S
  M=self.A
  V=self.V+self.p[None,:,:]
  self.meas=np.einsum('ij,ijk->ik',M*(1+self.h),V)/(M@(1+self.h))[:,None]
  self.jac=(V-self.meas[:,None,:])*M[:,:,None]
  self.null=self.jac.transpose(0,2,1)@self.B
  E=self.null[self.k].reshape(-1,self.m)
  y=np.einsum('ijk,j->ik',self.jac[self.k],self.h).ravel()
  self.E,self.Y=intersect(E,y)
  self.joint=None
 def targets(self):
  widths=np.array([(b-a)/2 for a,b in self.bounds])
  T=self.null*widths
  X=T[self.k].reshape(-1,self.m)
  if self.k:
   _,s,L=np.linalg.svd(X,full_matrices=False)
   V=L[s>1.e-11*max(1e-12,s.max())]
   T=T-(T@V.T)@V
  # Three-dimensional target directions, ranked on the projected field, with exploration.
  blocked=set(self.k);choices=[]
  for _ in range(4):
   score=np.sum(T*T,axis=(1,2));score[list(blocked)]=-1
   if score.max()<1.e-20:break
   i=int(np.argmax(np.round(score/score.max(),10)))
   W,s,H=np.linalg.svd(T[i],full_matrices=False);u=W[:,0]
   if u[np.argmax(abs(u))]<0:u=-u
   choices.append((i,u));blocked.add(i);H=H[s>s[0]*1.e-10]
   T=T-(T@H.T)@H
  for _ in range(2):
   a=self.meas.copy()
   # Place the extra directions where the estimated baseline or unexplored position mass is largest.
   b=np.linalg.norm(a,axis=1)+np.linalg.norm(self.A,axis=1)
   b[list(blocked)]=-1
   if b.max()<0:break
   i=int(np.argmax(np.round(b,10)));blocked.add(i)
   u=a[i];t=np.linalg.norm(u)
   choices.append((i,u/t if t>1e-6 else np.array([2.,1.,0.])/np.sqrt(5)))
  return choices
 def weight(self,k,u):
  c=self.A[k]*((self.V[k]+self.p)@u-1)
  ans=lp(-(c@self.B),self.L,self.r,self.E,self.Y,self.bounds)
  if not ans.success:return
  delta=self.B@ans.x
  return fmt((np.rint(delta*R),self.z[1]))
 def full(self,k,u):
  B=self.B;A=self.A[k]
  if self.joint is None:
   L=sp.hstack([-self.lim[:,None]*np.repeat(B,len(LIMITS),0),self.fac],format='csr')
   b=self.lim
   if self.L is not None:
    L=sp.vstack([L,sp.csr_matrix(np.pad(self.L,((0,0),(0,3*self.n))))])
    b=np.r_[b,self.r]
   E=yy=None
   if self.k:
    F=self.A[self.k]
    J=((self.V[self.k]-self.y[:,None,:])*F[:,:,None]).transpose(0,2,1)@B
    E=sp.hstack([J.reshape(-1,self.m),sp.kron(F,np.eye(3))],format='csr')
    yy=self.y.ravel()
   self.joint=(L,b,E,yy)
  c=np.r_[(A*(self.V[k]@u-1))@B,(A[:,None]*u).ravel()]
  res=lp(-c,*self.joint,self.bounds+[(None,None)]*(3*self.n))
  if not res.success:return
  d=B@res.x[:self.m]
  p=res.x[self.m:].reshape(self.n,3)/(1+d[:,None])
  return fmt((np.rint(d*R),snap(p)))
 def run(self):
  z=self.anchor()
  if z is None:return {'status':'anchor-open'}
  if not self.m:return {'status':'no-weight-proposal','anchor':z}
  self.setup(z)
  rays=[];seen=set();rejected=0
  for i,(idx,u) in enumerate(self.targets()):
   for sign in [1,-1]:
    for method in ['weight','full']:
     self.cnt+=1
     p=getattr(self,method)(idx,u*sign)
     if not p or not self.ver.replay(p,self.hist):
      rejected+=1;continue
     c=self.ver.certify(z,p,idx)
     if not c:continue
     key=str(p)
     if key not in seen:
      c.update(end=p,kind=self.ver.kind(z,p,self.hist),mode=method)
      seen.add(key);rays.append(c)
     break
  return dict(status='opposite' if rays else 'search-open',anchor=z,rays=rays,solves=self.cnt,invalid=rejected)
