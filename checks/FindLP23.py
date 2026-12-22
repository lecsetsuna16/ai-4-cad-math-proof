"""Optional offline synthesis. The archived proposals are sufficient for the proofs.
No true net is read. The locations of proof witnesses are design variables, not
observations of an unknown part. Requires SciPy HiGHS and NumPy."""
from Cases22 import *
import numpy as np, time
from scipy import sparse as sp
from scipy.optimize import linprog
def univ(C):
 T=[]
 for box,t in C.g['charts']:
  V=np.zeros((11,19))
  for l,vs in enumerate(t[0]):
   for j,r in vs:V[l,j%19]=r
  T.append(V/V.sum(axis=1)[:,None])
 return T
def bv(T,v):
 a=int(v>=.5)
 w=2*v-a
 r=lambda k:np.array([comb(k,i)*w**i*(1-w)**(k-i)for i in range(k+1)])
 return r(10)@T[a],20*r(9)@np.diff(T[a],axis=0)
class Sparse:
 def __init__(self,n):
  self.n=n;self.i=[];self.j=[];self.x=[];self.b=[]
 def put(self,I,V,b):
  I=np.asarray(I).flatten();V=np.asarray(V).flatten()
  z=abs(V)>1e-10
  self.i.extend([len(self.b)]*int(z.sum()));self.j.extend(I[z]);self.x.extend(V[z]);self.b.append(b)
 def mat(self):
  return sp.csr_matrix((self.x,(self.i,self.j)),shape=(len(self.b),self.n))
def setup(C,v1=.45,v2=.55,a=.39,b=.39,signs=(1,1),margin=0.251,R=.035,aw=None,dmax=None,safety=.1,stop=12,verbose=False,shared=1,ipm=True,weighted=False,degree=6,one=False):
 t0=time.time()
 M=C.M;t=M/1e7
 Q=np.array(C.Q[0],float).reshape(7,19,3)
 w0=np.array(C.Q[1],float).reshape(7,19)[:,0]
 T=univ(C)
 n=133*4+1
 idx=np.arange(n-1).reshape(7,19,4)
 lim=n-1
 B=Sparse(n);E=Sparse(n)
 cost=np.zeros(n);cost[lim]=-1
 if aw is None:aw=11 if M==5000 else 5.9
 if dmax is None:dmax=.95
 p=np.array([1.26,1.26,5000/3969])*1.2
 faces=[]
 for a1 in np.eye(3):
  for m in (1,-1):faces.append((m*a1/p,.5))
 for a1 in product([-1,1],repeat=3):faces.append((np.array(a1)/p,.75))
 if weighted:
  N=np.array(kernels(C)[0],float)[[7,13]].T
  Z=np.array([bv(T,v)[0]for v in (v1,v2)])@N
  ng=degree+1
  U=np.array(rows(C.j['G'][3],[F(max(1,min(65535,round((1-np.cos(np.pi*i/degree))*32768))))for i in range(ng)]),float)
  if degree==6:U=np.array(rows(C.j['G'][3],[F(round((1-np.cos(np.pi*i/6))*32768))for i in range(7)]),float)
  lift=np.array([[comb(degree,j)*(comb(6-degree,i-j) if i>=j else 0)/comb(6,i)for j in range(ng)]for i in range(7)])
  C1=(abs(np.linalg.inv(U))if degree==6 else abs(lift@np.linalg.inv(U@lift)))@(U@w0)
  C2=abs(N@np.linalg.inv(Z))@(1/np.sqrt(1-np.array([a,b])**2))
  if one:
   Pn=np.array(kernels(C)[0],float);V=bv(T,v1)[0]
   p=max(Pn,key=lambda v:abs(V@v));C2=abs(p/(V@p))/np.sqrt(1-a*a)
  ratios=C1[:,None]*C2[None,:]*(1+t*aw)/w0[:,None]/M
 for i in range(7):
  for j in range(19):
   for face,c in faces:
    B.put([*idx[i,j],lim],[-c*t,*face,(abs(face[1])+.002)*(ratios[i,j] if weighted else 1/w0[i])],c-.001)
 for k,rep in C.H:
  x,y=C.menu[k];V=bv(T,y/65536)[0]
  U=np.array(rows(C.j['G'][3],[x])[0],float)*w0;U/=U.sum()
  L=U[:,None]*V[None,:]
  A=np.einsum('ij,ijk->k',L,Q)
  for q in range(3):
   I=idx[:,:,[0,1+q]]
   row=np.stack([L*((Q[:,:,q]-A[q])/10-t*rep[q]/M),L],axis=-1)
   E.put(I,row,rep[q]/M)
 g1=(1-margin/M)*signs[0]*np.array([a,np.sqrt(1-a*a),0])
 g2=(1-margin/M)*signs[1]*np.array([-b,np.sqrt(1-b*b),0])
 for v,g in [(v1,g1),(v2,g2)]:
  V,D=bv(T,v)
  for i in range(7):
   z=V@Q[i];dz=D@Q[i]
   for h in range(3):
    E.put(idx[i,:,[0,1+h]],np.array([V*((Q[i,:,h]-z[h])/10-t*g[h]),V]),g[h])
   x=D*((Q[i]-z)@g/10-t*(g@g))-V*(dz@g/10)
   E.put(idx[i],np.column_stack([x,D[:,None]*g])/20,0)
   if i and shared:
    for y in [V,D/20]:
     E.put(idx[[i,0],:,0],[y,-y],0)
 bounds=([(-aw,aw)]+[(-.78,.78)]*3)*133+[(-2,dmax)]
 Z=np.unique(np.r_[np.linspace(0,1,301),v1,v2])
 V=np.array([bv(T,v)[0] for v in Z])
 Qv=np.einsum('kq,iqc->ikc',V,Q)
 maxs=1-safety*np.minimum(1,(np.minimum(abs(Z-v1),abs(Z-v2))/R)**2)-margin/M
 for _ in range(stop):
  res=linprog(cost,A_ub=B.mat(),b_ub=B.b,A_eq=E.mat(),b_eq=E.b,bounds=bounds,method='highs-ipm' if ipm else 'highs',options={**({'run_crossover':'off'}if ipm else {}),'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
  if res.status==4:
   res=linprog(cost,A_ub=B.mat(),b_ub=B.b,A_eq=E.mat(),b_eq=E.b,bounds=bounds,method='highs')
  if not res.success:
   if verbose:print(res.message)
   return
  X=res.x[:-1].reshape(7,19,4)
  W=X[:,:,0]
  R0=1+t*W
  A=np.einsum('kq,iqc->ikc',V,X[:,:,1:]+W[:,:,None]*Q/10)
  D=(A-(W@V.T)[:,:,None]*Qv/10)/(R0@V.T)[:,:,None]
  mag=np.linalg.norm(D,axis=2)
  excess=mag-maxs
  if verbose:print('round',_,len(B.b),res.x[-1],excess.max(),np.unravel_index(excess.argmax(),excess.shape),flush=True)
  if excess.max()<2e-7:break
  for i,row in enumerate(excess):
   for j in np.where(row>1e-7)[0]:
    if row[j]<row[max(0,j-1)] or row[j]<row[min(len(row)-1,j+1)]:continue
    e=D[i,j]/mag[i,j]
    Vj=V[j]
    part=((Q[i]-Qv[i,j])@e/10-t*maxs[j])
    B.put(idx[i],np.column_stack([Vj*part,Vj[:,None]*e]),maxs[j])
 t1=time.time()
 print(M,v1,v2,a,b,signs,'gap %.4f'%res.x[-1],'error %.8g'%excess.max(),_,'sec %.2f'%(t1-t0),flush=True)
 return dict(X=X.tolist(),margin=margin,amps=[v1,v2],g=[g1.tolist(),g2.tolist()],err=excess.max(),slack=res.x[-1])

from Build23 import seed,unpack
def trylift(C,rec,z,g,probes,K):
 M=C.M
 X,W=z
 sides=[F(M*6,5)*s for s in [F(63,50),F(63,50),F(5000,3969)]]
 L=[]
 for p,q,w in zip(X,C.Q[0],W):
  x=[abs(a-b)*10**6/s for a,b,s in zip(p,q,sides)]
  L.append(min(F(1,2)-x[1],F(3,4)-sum(x))*sides[1]*w)
 L=np.array(L,float)
 W=np.array(W,float).reshape(7,19)
 U=np.array(rows(C.j['G'][3],[s[0]for s in probes]),float)
 V=np.array(rows(C.j['G'][4],[s[1]*65536 for s in probes]),float)
 D=np.einsum('ij,ij->i',U@W,V)
 N=np.kron(np.eye(7),K)
 F0=np.einsum('ij,ik->ijk',U,V@K).reshape(len(U),14)
 R=(g+rec['margin'])/np.sqrt(1-rec['g'][0][0]**2)-0.
 A=np.kron(F0,np.eye(len(U)))
 E=np.diag(D*R/M)
 n=14*len(U);B=Sparse(n+1)
 P=np.arange(n).reshape(14,len(U))
 for i in range(133):
  h=np.nonzero(abs(N[i])>1e-8)[0]
  for a in [1,-1]:
   B.put([*P[h,0],n],[*(a*N[i,h]),-L[i]/M],0)
 for it in range(100):
  res=linprog([0]*n+[1],A_ub=B.mat(),b_ub=B.b,A_eq=sp.csr_matrix(np.c_[A,np.zeros(len(A))]),b_eq=E.flatten(),bounds=[(-2,2)]*n+[(0,4)],method='highs')
  if not res.success:return
  y=res.x[:-1].reshape(14,len(U));lhs=N@y;ratio=abs(lhs).sum(1)*M/L
  if max(ratio)<.994:
   return dict(loc=[[int(a),str(b)]for a,b in probes],L=(y*M*(1.002/max(ratio))**.5).tolist(),rho=max(ratio),goal=R)
  if res.x[-1]>=.994:return
  for i in np.where(ratio>=.994)[0]:
   h=np.nonzero(abs(N[i])>1e-8)[0]
   B.put([*P[h].flatten(),n],[*np.outer(N[i,h],np.sign(lhs[i])).flatten(),-L[i]/M],0)
def points(n,v,a=1,b=65535):
 return [(round(a+(b-a)*(1-np.cos(i*np.pi/max(1,n-1)))/2),F(str(v)))for i in range(n)]

def run(dest):
 import scipy
 print('scipy',scipy.__version__,'numpy',np.__version__)
 # tau, peak location + direction, requested reserve, witness nodes
 cases=[(0,'1/4',.44,.30,.251,.54,9.5,6,False,None),
        (1,'1/4',.425,.27,.251,.54,5.8,6,False,None),
        (0,'5',.44,.30,5000*.00101,5000*.00212,9.5,3,False,(4,4,65535)),
        (1,'25',.425,.27,25.25,55,5.8,3,True,(5,1,65535)),
        (1,'50',.425,.27,50.5,54,5.8,3,True,(3,0,55000))]
 data=[]
 for mi,g,v,a,margin,dmax,aw,d,one,spec in cases:
  C=Case(META[mi])
  R=setup(C,v,1-v,a=a,b=a,stop=14,dmax=dmax,aw=aw,safety=.008 if g!='5'else .009,weighted=True,degree=d,one=one,margin=margin)
  assert R
  lift=None
  if spec:
   n,m,x=spec;Q=points(n,v,1,x)+points(m,1-v,1,x)
   K=np.array(kernels(C)[0],float)[[7,13]].T
   lift=trylift(C,R,unpack(C,seed(C,R)),int(g),Q,K)
   assert lift
  data.append(dict(tau_nm=C.M,gamma_nm=g,proposal=R,lift=lift))
 print('proposal comparison',data==readj('Hints-23.json'))
 if dest:
  assert not Path(dest).exists()
  Path(dest).write_text(json.dumps(data,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':run(sys.argv[1]if len(sys.argv)>1 else None)
