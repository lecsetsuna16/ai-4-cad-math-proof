"""Precommitted search. Geometry/box -> two normalized and matched channels -> a chart.
The local root finder proposes rational endpoints. Bernstein tests certify the entire bands.
"""
from Discover28 import *
from Chart28 import fan
from collections import Counter
def solve_real(A,b):
 a=[list(row)+[t]for row,t in zip(A,b)]
 for k in range(len(a)):
  j=max(range(k,len(a)),key=lambda j:abs(a[j][k]));a[k],a[j]=a[j],a[k]
  if abs(a[k][k])<1e-14:raise ValueError('singular proposal')
  a[k]=[v/a[k][k]for v in a[k]]
  for l in range(len(a)):
   if k!=l:a[l]=[x-a[l][k]*y for x,y in zip(a[l],a[k])]
 return [row[-1]for row in a]
def proposal(M,times,s):
 # Unknowns u1,v1,u2,v2. Equality of projected nuisance coefficients.
 nums=[sub(M.base,sc(M.d,t))for t in times]+[M.P,M.R,M.N]
 fs=[tuple([(i,j,float(c))for (i,j),c in q.items()])for q in nums]
 def jet(k,x,y):
  p=fs[k]
  return (sum(c*x**i*y**j for i,j,c in p),
          sum(i*c*x**(i-1)*y**j for i,j,c in p if i),
          sum(j*c*x**i*y**(j-1)for i,j,c in p if j))
 # Starting coordinates are found on the implicit P-zero graph by scalar search.
 X=[];p0,p1=linv(M.P)
 for t in times:
  l=0.;r=1.
  for _ in range(40):
   x=(l+r)/2;y=-float(val(p0,x,0))/float(val(p1,x,0))
   if float(val(M.base,x,y))<t*float(val(M.d,x,y)):l=x
   else:r=x
  X.extend([x,y])
 for step in range(12):
  def ratiojet(i,h):
   a,b,c=jet(i,*X[2*h:2*h+2]);d,e,f=jet(4,*X[2*h:2*h+2])
   r=[0.0]*4;r[h*2]=(b-a*e/d)/d;r[h*2+1]=(c-a*f/d)/d
   return a/d,r
  D=[];Z=[]
  for h in (0,1):
   v,r=ratiojet(h,h);D.append(r);Z.append(float(s)-v)
  if M.R:
   for k in [2,3]:
    v0,r0=ratiojet(k,0);v1,r1=ratiojet(k,1)
    D.append([j-r for j,r in zip(r0,r1)]);Z.append(v1-v0)
  else:
   for h in (0,1):
    v,r=ratiojet(2,h);D.append(r);Z.append(-v)
  change=solve_real(D,Z)
  X=[a+b for a,b in zip(X,change)]
  if max(map(abs,change))<1e-13:break
 if min(X)<=0 or max(X)>=1:raise ValueError('proposal domain')
 x=[F(round(10**13*y),10**13)for y in X]
 return [x[:2],x[2:]]
def prepare(M,times,side):
 # First find the same projected nuisance at each pair of corresponding endpoints.
 W=[proposal(M,times,b)for b in [-side,side]]
 centers=list(zip(*W));common=[]
 for term in [M.P,M.R]:
  vals=[sum(val(term,*q)/val(M.N,*q) for q in row)/2 for row in W]
  a,b=(sum(vals)/2,(vals[1]-vals[0])/(2*side))
  common.append([F(round(v*10**13),10**13)for v in(a,b)])
 masks=[];Y=F(0)
 for corner in M.corners:
  rest=corner[2:]+[0]*(4-M.n)
  z=1+dot(rest,[q[1]for q in common])
  if z<=0:raise ValueError('bad multiplier')
  masks.append(z)
  Y=max(Y,abs((corner[1]-dot(rest,[q[0]for q in common]))/z))
 out=[]
 for ends,t in zip(centers,times):
  n,e,d,p,r,b=[line(form,*ends)for form in [M.N,M.E,M.d,M.P,M.R,M.base]]
  f=sub(b,sc(d,t));vmin,vmax=ratio(e,n)
  der1=sub(mul(der(f),n),mul(f,der(n)));low,high=ratio(der1,mul(n,n))
  if low<=0:raise ValueError('wrong order')
  q=[val(f,z,0)/val(n,z,0)for z in (0,1)]
  if not q[0]<-Y<Y<q[1]:raise ValueError('uncovered')
  res=[sub(g,add(sc(n,a),sc(f,b1)))for g,(a,b1)in zip([p,r],common)]
  approx=max(magnitude(lin(res,corner[2:]+[0]*(4-M.n)),n)for corner in M.corners)
  out.append(dict(t=t,ends=ends,amin=vmin,amax=vmax,drift=approx,deriv=high,
          slope_floor=low,Dmax=ratio(d,n)[1],margin=min(-q[0],q[1])-Y,m=packed(f),den=packed(n)))
 diff=(out[1]['amin']-max(0,out[0]['amax']))/max(masks)
 if diff<=0:raise ValueError('gain')
 return dict(s=side,bands=out,gain=diff,Y=Y,common=common,lambda_min=min(masks),lambda_max=max(masks))
def price(M,W,p,b,K,H,g,beta,exponent):
 N=2**p;g0=N//g
 w=(K//2)*beta/N
 er=M.lip[2]*w+(5+sum(M.lip[:2]))/2**(b+1)
 if exponent==0:C1=(N-3*g0)//3
 else:C1=(2**exponent-2)//K
 C2=N-3*g0-C1
 if C1<=0 or C2<=0:return 'capacity',None
 pieces=[]
 for band,I,C in zip(W['bands'],[g0,2*g0+C1],[C1,C2]):
  eps=(band['drift']+band['Dmax']*er)/W['lambda_min']
  A,B=band['ends']
  if min(min(A),min(B),1-max(A),1-max(B),A[1]-A[0]/4,B[1]-B[0]/4)<2*(w+F(1,2**b)):return 'trim',None
  pieces.append(dict(band,I=I,C=C,err=eps,width=band['deriv']/(K*C)))
 err=sum(a['err'] for a in pieces)
 guard=err+gamma/1000
 bound=(sum(a['width']for a in pieces)+guard+err)/W['gain']
 if guard>=pieces[-1]['margin']:return 'sentinel',None
 if bound>=gamma:return 'accuracy',None
 price_0=(K*C1-1).bit_length()+2
 return 'candidate',dict(W,bands=pieces,guard=guard,radius=bound,budget=price_0,p=p,b=b,K=K,shift=H,g=g,beta=beta,mu=M.mu)
def verify_chart(P):
 N=2**P['p'];Z=[(0,(F(0),F(0)))]
 for a in P['bands']:Z.extend([(a['I'],a['ends'][0]),(a['I']+a['C'],a['ends'][1])])
 Z.append((N,(F(1),F(1))))
 try:L,H,tri=fan(N,P['K'],P['shift'],P['mu'],P['beta'],Z)
 except (AssertionError,ZeroDivisionError):return None
 if max(L,H)>10000:return None
 return dict(P,centers=Z,forward=L,inverse=H,triangles=len(tri))
def main():
 allplans={};lines=[]
 for name in ['B',*get('R28_public.json')['columns']]:
  M=discover(name)
  counts=Counter();fail={};best=None;tested=[];models=[]
  def note(key,sample):
   counts[key]+=1
   if key not in fail:fail[key]=sample
  for tt in combinations([F(i,2)for i in range(1,10,2)],2):
   for s in [F(x,10**6)for x in (10020,10100,10400)]:
    try:W=prepare(M,tt,s)
    except (ArithmeticError,ValueError)as e:note(str(e),[tt,s]);continue
    models.append(W)
  print(name,'eligible band pairs',len(models),flush=True)
  for W in models:
   for K,g,t,ex in product(range(3,28,2),[16,32],[7500,8000,9000],[15,16,17,0]):
    H=K//2
    why,P=price(M,W,15,34,K,H,g,F(1,t),ex)
    if not P:note(why,[W['s'],[a['t']for a in W['bands']],K,g,t,ex]);continue
    tested.append(P)
  # Exact lower bound for each score includes the error guarantee. Only
  # test the affine chart in that order up to the first acceptable one.
  key=lambda P:(P['budget'],P['radius'],P['K'],P['g'],P['beta'])
  for item in sorted(tested,key=key):
   z=verify_chart(item)
   if z!=None:best=z;break
   note('map',[item['K'],item['beta']])
  S=dict(winner=best,curve_options=len(models),first_failures=fail,counts=dict(counts),accuracy_pass=len(tested))
  allplans[name]=S
  print(name,dict(counts),len(tested),None if not best else
       (best['budget'],best['K'],best['beta'],best['s'],float(best['radius']),float(best['inverse']),[a['t']for a in best['bands']]),flush=True)
 dump('Plans-28.json',allplans)
if __name__=='__main__':main()
