"""Generator only. The public response has its own unlabelled control columns.
No evaluation sources/answers/strategy graphs in the inputs. Standard library.
"""
from Poly28 import *
import sys,random,zipfile
from Core29 import protocol
def source(i):
 with zipfile.ZipFile(D/'First-28.zip')as z:
  get0=lambda f:json.loads(z.read(f))
  if i==0:
   r=get0('Public-27.json')
   cols=[read([[*ij,w]for ij,w in zip(r['terms'],col)if w]) for col in zip(*r['weights'])]
   mid=[sum(map(F,x))/2 for x in r['box']];box=[F(h)-m for (_,h),m in zip(r['box'],mid)]
   d=pc(1);base=lin(cols,mid)
  else:
   r=get0('R28_public.json');d=read(r['denominator']);base=read(r['base'])
   cols=list(map(read,list(r['columns'].values())[i-1]));box=[F(1,400)]*4
  return d,base,cols,box
def cube(width):return list(product(*[(-x,x)for x in width]))
def random_frac(R):return F(R.choice((1,2,3,4,5,6,7)),R.randint(2,8))
def parameter_change(cols,b,W,R,kind):
 n=len(cols);I=eye(n);offset=[F(0)]*n
 if kind=='perm':
  I=I[1:]+I[:1]
 if kind in ('dense','lift'):
  for _ in range(4*n):
   i,j=R.sample(range(n),2)
   t=random_frac(R)*R.choice([-1,1])
   I[i]=[x+t*y for x,y in zip(I[i],I[j])]
  offset=[random_frac(R)/100 for i in range(n)]
 A=inv(I)
 # new y = I*old_theta + offset. Present only an unordered V-polytope.
 V=[[dot(r,z)+t for r,t in zip(I,offset)]for z in cube(W)]
 cols=[lin(cols,row)for row in zip(*A)]
 b=sub(b,lin(cols,offset))
 if kind=='lift':
  h=[random_frac(R)for i in range(n)]
  for z in V:z.append(dot(z,h))
  q=add(sc(mul(u,v),2),u)
  cols=[sub(p,sc(q,x))for p,x in zip(cols,h)]+[q]
 R.shuffle(V)
 return b,cols,V
def mob(A,k1,k2,swap):
 # Substitute independently using binomial expansion of (1+(k-1)x)^l.
 a,b=max(deg(p,0)for p in A),max(deg(p,1)for p in A)
 def binom(x,p,i,k):
  return add(*(sc(power(x,i+t),k**i*comb(p-i,t)*(k-1)**t)for t in range(p-i+1)))
 return [add(*(sc(mul(binom(v if swap else u,a,i,k1),binom(u if swap else v,b,j,k2)),z)for(i,j),z in p.items()))for p in A]
def elevate(net,axis):
 if axis:net=list(zip(*net))
 a=len(net)
 out=[net[0]]
 for i in range(1,a):
  out.append([[F(i,a)*l+(1-F(i,a))*r for l,r in zip(x,y)]for x,y in zip(net[i-1],net[i])])
 out.append(net[-1])
 return [list(x)for x in zip(*out)]if axis else out
def cut_rows(t,rows):
 left=[];right=[]
 while True:
  left.append(rows[0]);right.append(rows[-1])
  if len(rows)==1:break
  rows=[[(1-t)*a+t*b for a,b in zip(r,s)]for r,s in zip(rows,rows[1:])]
 return left,right[::-1]
def split(net,axis,t):
 if not axis:net=list(zip(*net))
 pairs=[cut_rows(t,row)for row in net]
 return [[list(x)for x in zip(*l)]if not axis else l for l in zip(*pairs)]
def encode(V,polys,kind,R):
 P=[];C=dict(contract=protocol.copy(),vertices=V,patches=P)
 if kind=='power':
  P.append(dict(rect=[0,1,0,1],power=list(map(packed,polys))))
  return C
 a=max(deg(p,0)for p in polys);b=max(deg(p,1)for p in polys)
 data=list(zip(*(bern(p,a,b)for p in polys)))
 net=[data[(b+1)*i:(b+1)*(i+1)]for i in range(a+1)]
 net=elevate(elevate(net,0),1)
 if kind=='raised':nets=[([0,1,0,1],net)]
 else:
  x=F(R.randint(2,7),9);y=F(R.randint(2,5),7)
  nets=[]
  for (l,r),p in zip([(0,x),(x,1)],split(net,0,x)):
   for(s,t),q in zip([(0,y),(y,1)],split(p,1,y)):
    nets.append(([l,r,s,t],q))
  R.shuffle(nets)
 for rect,z in nets:
  P.append(dict(rect=rect,degree=[len(z)-1,len(z[0])-1],bern=[list(t)for row in z for t in row]))
 return C
def instance(family,variant,r):
 d,b,A,W=source(family)
 if variant=='smaller':W[0]*=F(4,5)
 kind={'columns':'perm','dense':'dense','lift':'lift','mixed':'dense','all':'lift'}.get(variant,'same')
 b,A,V=parameter_change(A,b,W,r,kind)
 P=[d,*[mul(d,q)for q in [sc(u,100),sc(v,100),sc(mul(u,v),10),sub(v,sc(u,F(1,4)))]],b,*A]
 if variant=='wrongtrim':P[4]=mul(d,sub(v,sc(u,F(1,2))))
 if variant in ('warp','mixed','all'):
  x=F(r.randint(2,5),r.randint(6,8));y=F(r.randint(4,7),r.randint(1,3))
  P=mob(P,x,y,variant!='warp')
 if variant in ('factor','negative','mixed','all','zero','legacy'):
  Z=add(pc(1),sc(mul(u,v),random_frac(r)),sc(power(v,2),random_frac(r)),sc(u,random_frac(r)))
  if variant=='negative':Z=sc(Z,-random_frac(r))
  if variant=='zero':Z=power(sub(sc(u,2),pc(1)),2)
  if variant=='legacy':Z=add(pc(1),v)
  P=[mul(q,Z)for q in P]
 kind={'elevated':'raised','split':'split','all':'split','broken':'split'}.get(variant,'power')
 obj=encode(V,P,kind,r)
 if variant=='broken':obj['patches'][0]['bern'][0][5]+=F(1,100)
 if variant=='early':obj['contract']['chart']='round native before physical'
 return obj
dev=['plain','legacy','dense','split','all','zero']
hold=['columns','factor','negative','dense','lift','warp','elevated','split','mixed','all','zero','wrongtrim','broken','early','smaller']
def generate(test):
 R=random.Random(792917 if test else 803)
 data=[];names=[]
 for fam in range(3):
  for k in (hold if test else dev):
   names.append([fam,k]);data.append(instance(fam,k,R))
 order=list(range(len(data)));R.shuffle(order)
 return [json.loads(json.dumps([x[i]for i in order],default=str))for x in [data,names]]
if __name__=='__main__':
 test='--hold'in sys.argv;data,labels=generate(test)
 dump('Study29.json'if test else 'Dev29.json',data)
 dump('StudyKey29.json'if test else 'DevKey29.json',labels)
 print('generated',len(data))
