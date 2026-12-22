"""Numerical verifier. Only the reconstructed rational estimator is evaluated.
A signed enclosure for the task is returned, not an assumption of feasible data."""
from Pilot24 import *
from heapq import heappush,heappop
def tensor(T,X,w,Q,d):
 def mat(A,W):
  H=[[v]+[t*v for t in p]for p,v in zip(A,W)]
  k=lcm(*(u.denominator for r in H for u in r))
  return [[int(k*u)for u in r]for r in H]
 def combine(t,M):return [sum(k*M[i][s]for i,k in t)for s in range(4)]
 E=mat(X,w);B=mat(Q,d)
 m=len(T)-1;n=len(T[0])-1
 A=[(i,j,combine(t,E),combine(t,B))for i,line in enumerate(T)for j,t in enumerate(line)]
 R=[[[0,0,0,0]for i in range(2*n+1)]for j in range(2*m+1)]
 for i,j,e,_ in A:
  for p,l,_,b in A:
   r=R[p+i][j+l];r[0]+=e[0]*b[0]
   for t in [1,2,3]:r[t]+=e[t]*b[0]-b[t]*e[0]
 D=lcm(*(comb(2*m,k)for k in range(2*m+1)))*lcm(*(comb(2*n,k)for k in range(2*n+1)))
 return [[[x*(D//(comb(2*m,i)*comb(2*n,j)))for x in r]for j,r in enumerate(line)]for i,line in enumerate(R)]

def halves(T,axis):
 # de Casteljau half subdivision on the full product, not a sampled maximum.
 if axis:T=list(zip(*T))
 n=len(T)-1
 L=[];R=[];q=T
 for k in range(n,-1,-1):
  L.append([[x<<k for x in c]for c in q[0]])
  R.append([[x<<k for x in c]for c in q[-1]])
  q=[[[u+v for u,v in zip(a,b)]for a,b in zip(x,y)]for x,y in zip(q,q[1:])]
 R.reverse()
 if axis:return list(zip(*L)),list(zip(*R))
 return L,R


def basis_table(c,k):
 G=c.C[k];z=lcm(*(x.denominator for r in G for x in r))
 return [[[(19*i+j,int(x*z)*comb(6,i)*comb(10,t))for j,x in enumerate(r)if x]for t,r in enumerate(G)]for i in range(7)]
def verdict(P,Y,rads,gamma,contract,cap=3000):
 c=P.c;M=c.M
 # Round to an accurately controlled internal grid. This is not another observation.
 den=10**15
 X=[[F(round(x*den/w),den)for x in row]for row,w in zip(Y,P.W)]
 rr=sum((a+F(1,den))**2 for a in rads)
 res=F(isqrt(int(rr*10**32))+1,10**16)
 T=[];low=F(0);where=None;cnt=0
 def push(k,H,key,box):
  nonlocal low,where,cnt
  cnt+=1;num=0;div=1
  for row in H:
   for w,a,b,d in row:
    assert w>0
    y=a*a+b*b+d*d
    if y*div>num*w*w:num=y;div=w*w
  hi=F(num,div)
  heappush(T,(-hi,k,key,box,H))
  for i,j in product((0,-1),repeat=2):
   w,a,b,d=H[i][j];z=F(a*a+b*b+d*d,w*w)
   # corners are in the closure of the open retained square
   if z>low:low=z;where=[box[0 if i==0 else 1],box[2 if j==0 else 3]]
 for k in (0,1):push(k,tensor(basis_table(c,k),X,P.W,c.Q,c.D),'',(F(0),F(1),*c.bounds[k:k+2]))
 while True:
  top=-T[0][0];ver=None
  a=F(isqrt(int(low*10**30)),10**15)-res
  b=F(isqrt(int(top*10**30))+1,10**15)+res
  if b<=M:ver='pass'
  elif a>M:ver='fail'
  elif contract=='promise'and b<M+gamma:ver='pass'
  elif contract=='promise'and a>M-gamma:ver='fail'
  elif contract=='review'and a>M-gamma and b<M+gamma:ver='review'
  if ver or cnt>=cap:
   return dict(label=ver or 'numeric-open',cells=cnt,radius_nm=str(res),E_interval=[str(a),str(b)],low_corner=where)
  _,k,key,box,H=heappop(T)
  # Refine v first for narrow ridges. Continue to split both axes.
  axis=1 if len(key)%3!=2 else 0
  for d,B in enumerate(halves(H,axis)):
   r=list(box);i=axis*2;r[i+1-d]=(r[i]+r[i+1])/2
   push(k,B,key+str(d),tuple(r))
def local_result(P,intervals,gamma,contract):
 target=[]
 for j in range(14):
  a=[]
  for i in range(3):
   l,r=intervals[3*j+i]
   a.append(P.r[j][i]+F(l+r,2*10**8))
  target.append(a)
 radii=[F(232,100)/P.c.m*max(F(r-l,2*10**8)for l,r in intervals[i::3])for i in range(3)]
 Z=fit(P.c,P.W,P.old,target,P.S0)
 return verdict(P,Z.A,radii,gamma,contract)
