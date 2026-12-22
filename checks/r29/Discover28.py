"""Source-independent task extraction and algebraic search. Templates and unsupported cases are explicit."""
from Poly28 import *
from types import SimpleNamespace
gamma=F(1,10**7)
def model(name):
 pub=get('R28_public.json')
 if name=='B':
  r=get('Public-27.json')
  cols=[read([[*ij,w]for ij,w in zip(r['terms'],col)if w]) for col in zip(*r['weights'])]
  mid=[sum(map(F,x))/2 for x in r['box']];box=[F(h)-m for (_,h),m in zip(r['box'],mid)]
  base=lin(cols,mid);d=pc(1)
 else:
  cols=list(map(read,pub['columns'][name]));d=read(pub['denominator']);base=read(pub['base'])
  box=[F(pub['theta_box_each'][1])]*len(cols);mid=[F(0)]*len(cols)
 n=len(cols);q=val(d,1,1);c=[val(f,1,1)/q for f in cols]
 assert min(bern(d,deg(d,0),deg(d,1)))>0 and val(base,1,1)==5*q
 assert all(val(f,0,0)==0 for f in cols+[base])
 grad=[coef(base,1-i,i)/coef(d,0,0) for i in (0,1)]
 assert base==mul(d,lin([u,v],grad))
 mu=grad[1]/sum(grad)
 def Dpart(f,i):return sub(mul(der(f,i),d),mul(f,der(d,i)))
 de=mul(d,d)
 # Global error propagation on the complete public box.
 dirs=[(1,0),(0,1),(-mu,1-mu)]
 derivatives=[[lin([Dpart(f,i)for i in (0,1)],r)for f in cols]for r in dirs]
 radii=[max(magnitude(lin(ps,w),de)for w in product(*[(-s,s)for s in box]))for ps in derivatives]
 assert all(a>b for a,b in zip(grad,radii[:2]))
 M=SimpleNamespace(name=name,cols=cols,mid=mid,box=box,d=d,base=base,c=c,n=n,grad=grad,mu=mu,lip=radii)
 return M
def orient(p):
 return next(x for k,x in sorted(p.items())if x)
def basis(M):
 c=M.c;n=M.n;cols=M.cols
 candidates=[]
 for w in product((-1,0,1),repeat=n):
  if not any(w)or dot(w,c):continue
  p=lin(cols,w)
  if not p or orient(p)<0:continue
  candidates.append((w,p))
 pure=[(w,f)for w,f in candidates if deg(f,1)==0]
 if pure:
  sol=[]
  for (q,den),(a,p),(b,r) in product(pure,candidates,candidates):
   if deg(p,1)!=1 or dot(q,a)or dot(a,b)or dot(q,b):continue
   if not all(sum(t*t for t in w)==n for w in(q,a,b)):continue
   score=(deg(p,0)+deg(p,1),len(p),len(r))
   sol.append((score,[c,q,a,b]))
  if not sol:raise ValueError('no orthogonal power template')
  W=min(sol)[1];directions=list(zip(*inv(W)))
 else:
  # Sparse dual chart for a single residual and a gain axis.
  sol=[]
  for j in range(n):
   if not c[j]:continue
   L=[sc(cols[j],1/c[j])]
   inds=[t for t in range(n)if t!=j]
   if len(inds)!=2:continue
   for s in (inds,inds[::-1]):
    dirs=[eye(n)[j]]
    dirs[0]=[x/c[j]for x in dirs[0]]
    for k in s:dirs.append([x-c[k]*y for x,y in zip(eye(n)[k],dirs[0])])
    E,Q,P=[lin(cols,w)for w in dirs]
    if deg(P,1)!=1 or orient(P)<0 or val(Q,F(1,2),F(1,2))>=0:continue
    sol.append(((deg(P,0)+deg(P,1),len(P),deg(E,1)),dirs))
  if not sol:raise ValueError('no sparse basis')
  directions=min(sol)[1];W=inv(list(zip(*directions)))
 if val(lin(cols,directions[1]),F(1,2),F(1,2))>0:
  directions[1]=[-x for x in directions[1]];W[1]=[-x for x in W[1]]
 M.W=W;M.forms=[lin(cols,w)for w in directions]
 M.E=M.forms[0];M.N=sc(M.forms[1],-1);M.P=M.forms[2];M.R=M.forms[3] if n==4 else {}
 assert all(lin(M.forms,w)==p for p,w in zip(cols,zip(*W)))
 assert W[0]==M.c
 M.corners=[[dot(r,t)for r in W]for t in product(*[(-x,x)for x in M.box])]
 return M
def rank_test(M):
 # On an interior arc rank <=2 requires all projected rows proportional.
 P0,P1=linv(M.P)
 if min(bern(P1,deg(P1,0),0))<=0:raise ArithmeticError('check exceptional fibers')
 NN=bern(M.N,deg(M.N,0),deg(M.N,1))
 assert min(NN)>=0 and max(NN)>0
 result=dict(W=M.W,forms=[packed(f)for f in M.forms],task=M.c,derivative=M.lip,
   eliminating_curve=[packed(sc(P0,-1)),packed(P1)],N_bernstein=NN)
 if M.R:
  assert not deg(M.N,1)
  # Use formal variable v for the UNKNOWN constant alpha, and u for the curve parameter.
  a=sub(mul(v,M.N),P0);b=P1;j=deg(M.R,1)
  pol=add(*(sc(mul(mul(power(u,i),power(a,k)),power(b,j-k)),z)for(i,k),z in M.R.items()))
  G=mul(M.N,power(b,j))
  equations=[[coef(pol,i,k)for k in range(1,j+1)]+[-coef(G,i,0),-coef(pol,i,0)] for i in range(1+max(deg(pol,0),deg(G,0)))]
  mat,piv=rref(equations,j+1)
  neg=any(all(t==0 for t in row[:-1])and row[-1] for row in mat)
  pos=not subxy(pol,u,pc(0))
  result.update(equations=equations,reduced=mat,linear_inconsistent=neg,zero_solution=pos)
  if not (neg or pos):
   # If alpha is fixed by the relaxed rows, substitute its true powers.
   fixed=next((r[-1]for r in mat if r[0]==1 and all(v==0 for v in r[1:-1])),None)
   if fixed!=None:
    H=subxy(pol,u,pc(fixed));R=rref(array([H,G]))[1]
    if len(R)>1:neg=True;result['power_contradiction']=str(fixed)
 else:pos=True;neg=False
 # P=0 defines a nonconstant interior graph hitting (1,1).
 assert val(P0,1,0)+val(P1,1,0)==0
 den=val(P1,F(1,2),0);f=-val(P0,F(1,2),0)/den
 assert F(1,8)<f<1
 result['minimum_arc_rank']=2 if pos else 3 if neg else 'open'
 return result
def discover(name):return basis(model(name))
if __name__=='__main__':
 out={}
 for name in ['B',*get('R28_public.json')['columns']]:
  A=discover(name);res=rank_test(A);out[name]=res
  print(name,res['minimum_arc_rank'],res['W'],res.get('reduced'),res['forms'],A.lip)
 dump('Discovery-28.json',out)
