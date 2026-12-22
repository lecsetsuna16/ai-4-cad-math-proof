"""Exact physical normalisation. No external CAS. Only actual public fields."""
from Poly28 import *
from math import lcm
from collections import Counter
from types import SimpleNamespace
from Discover28 import basis,rank_test
def need(x,msg):
 if not x:raise ValueError(msg)
protocol=dict(axes='registered reference in nm; scalar X shift; physical UV',trim='closed ge0',
              budget=[15,34,10000],gamma='1/10000000',limit=5,rounding='nearest-even XYZ nm',
              chart='one physical chart; round only at physical output',free='origin',price=[1,30,12])
def order(t):return(sum(t),t)
def quo(A,B):
 """Single divisor graded division in Q[u,v]."""
 a=dict(A);q={};r={};i,j=max(B,key=order)
 while a:
  k,l=max(a,key=order)
  if k<i or l<j:r[k,l]=a.pop((k,l));continue
  c=a[k,l]/B[i,j];q[k-i,l-j]=c
  for (p,s),b in B.items():
   z=p+k-i,s+l-j
   a[z]=a.get(z,0)-c*b
   if not a[z]:del a[z]
 return q,r
def reduce_all(vec):
 """Find least total degree H s.t. D divides H*A for each A. No choice of factor catalogue."""
 d,*a=vec
 need(bool(d),'zero polynomial')
 if not deg(d,0)+deg(d,1):return [sc(p,1/d[0,0])for p in vec]
 # Remainders are linear maps, evaluated in monomial order.
 mons=[];C=[]
 for s in range(max(map(sum,d))+1):
  for i in range(s+1):
   m={(i,s-i):F(1)};mons.append(m)
   C.append({(k,t):x for k,p in enumerate(a)for t,x in quo(mul(m,p),d)[1].items()})
  R=array(C)
  K=null(R)if R else eye(len(mons))
  if not K:continue
  need(len(K)==1,'nonunique minimal denominator')
  H=lin(mons,K[0]);y=lcm(*(x.denominator for x in H.values()))
  y=F(y,gcd(*(int(y*x) for x in H.values())))
  H=sc(H,y if val(H,0,0)>0 else -y)
  out=[H]
  for p in a:
   m,r=quo(mul(H,p),d);need(not r and mul(d,m)==mul(H,p),'cross product')
   out.append(m)
  return out
 raise ValueError('no denominator')
def positive(p):
 b=bern(p,deg(p,0),deg(p,1))
 if min(b)>0:return 1
 if max(b)<0:return -1
 raise ValueError('raw sign or zero unresolved')
def lin1(c,q,a):return add(pc(c),sc(q,a))
def change(A,mapx,mapy):
 """Same-degree homogenization under two separable rational substitutions."""
 bases=[]
 for axis,(x,d)in enumerate([mapx,mapy]):
  m=max(deg(a,axis)for a in A)
  bases.append([mul(power(x,j),power(d,m-j))for j in range(m+1)])
 return [add(*(sc(mul(bases[0][i],bases[1][j]),a)for (i,j),a in f.items()))for f in A]
def lens(q,k):return (sc(q,k),lin1(1,q,k-1))
def unpack_patch(p):
 l,r,s,t=map(F,p['rect'])
 need(0<=l<r<=1 and 0<=s<t<=1,'rectangle')
 if 'bern'in p:
  a,b=p['degree'];cols=list(zip(*p['bern'],strict=True))
  need(len(p['bern'])==(a+1)*(b+1),'net')
  def expand(A):
   # Reconstruct local Taylor coefficients from forward differences.
   d={(i,j):comb(a,i)*comb(b,j)*sum((-1)**(i+j-x-y)*comb(i,x)*comb(j,y)*F(A[x*(b+1)+y])
           for x in range(i+1) for y in range(j+1))for i in range(a+1)for j in range(b+1)}
   return {z:x for z,x in d.items()if x}
  A=[expand(x)for x in cols]
 else:
  A=list(map(read,p['power']))
 sign=positive(A[0])
 if 'bern'in p:need(all(F(t[0])>0 for t in p['bern']),'positive Bezier weights')
 if (l,r,s,t)!=(0,1,0,1):A=[subxy(z,lin1(-l/(r-l),u,1/(r-l)),lin1(-s/(t-s),v,1/(t-s)))for z in A]
 return A,sign
def flatten(inp):
 need(inp['contract']==protocol,'unsupported protocol')
 rects=[];L=[];area=0;signs=[]
 for p in inp['patches']:
  l,r,s,t=map(F,p['rect']);area+=(r-l)*(t-s)
  for x,y,h,k in rects:need(y<=l or x>=r or k<=s or h>=t,'overlap')
  rects.append((l,r,s,t))
  z,sign=unpack_patch(p);signs.append(sign)
  need(len(z)==6+len(inp['vertices'][0]),'field count')
  L.append(z)
 need(area==1,'missing domain')
 a=L[0]
 for z in L[1:]:
  need(all(mul(f,z[0])==mul(g,a[0])for f,g in zip(a,z,strict=True)),'pieces do not extend to one field')
 return a,signs
def register(vec):
 # Infer the physical coordinates U and V from the registered reference.
 D,X,Y,Z,T=vec[:5]
 out=[]
 for row in (X,Y):
  for j,q in enumerate((u,v)):
   if val(row,*((1,0)if j==0 else (0,1)))==100*val(D,*((1,0)if j==0 else (0,1)))!=0:
    x,y=(F(1,2),0)if j==0 else (0,F(1,2))
    z=val(row,x,y)/(100*val(D,x,y))
    need(0<z<1,'registration anchor')
    a=z/(1-z);n,d=lens(q,a)
    need(mul(row,d)==sc(mul(D,n),100),'reference mismatch')
    out.append((j,a));break
  else:raise ValueError('reference axis')
 need(out[0][0]!=out[1][0]and mul(Z,D)==sc(mul(X,Y),F(1,1000)),'registered Z')
 need(sc(T,400)==sub(sc(Y,4),X),'trim transport')
 return out
def restore(A,reg):
 xy=[None,None]
 for t,(j,k)in enumerate(reg):xy[j]=lens((u,v)[t],1/k)
 return change(A,*xy)
def canonical_dims(A,verts):
 d,*F0=A;f,*cols=F0
 # All incoming vertices are distinct. Recover edges as maximal-multiplicity directed differences.
 n=len(verts).bit_length()-1
 need(n in(3,4) and len(verts)==1<<n and len(set(verts))==len(verts),'expected parallelotope vertices')
 center=[sum(x)/F(len(verts))for x in zip(*verts,strict=True)]
 base=add(f,lin(cols,center))
 count=Counter(tuple(t-s for t,s in zip(y,x))for x in verts for y in verts if x!=y)
 raw=[]
 for direction,k in sorted(count.items()):
  if k!=1<<(n-1):continue
  r=lin(cols,direction)
  amp=val(r,1,1)/val(d,1,1)
  if amp>0:raw.append((sc(r,1/amp),amp/2,[x/amp for x in direction]))
 need(len(raw)==n,'unoriented or missing edges')
 # Deterministic order by physical response, not by raw variable number.
 raw.sort(key=lambda a:sorted(a[0].items()))
 forms,W,E=zip(*raw)
 need(len(rref(array(forms))[1])==n,'non-injective field')
 need(len(rref(E)[1])==n,'dependent edges')
 lifted={tuple(c+dot(col,t)for c,col in zip(center,zip(*E)))for t in product(*[(-w,w)for w in W])}
 need(lifted==set(verts),'joint vertices not a parallelotope')
 return [d,base,*forms],list(W),center,list(E)
def coeff(inp,mode):
 L,S=flatten(inp)
 reg=register(L)
 V=[tuple(map(F,r))for r in inp['vertices']]
 H=[L[0],*L[5:]]
 if mode!='raw':H=reduce_all(H)
 if mode=='intrinsic':
  H=reduce_all(restore(H,reg))
  H,width,center,E=canonical_dims(H,V)
  H=reduce_all(H) # eliminate factors retained only by unused ambient directions
  corners=list(product(*[(-w,w)for w in width]))
 else:
  need(reg==[(0,F(1)),(1,F(1))],'nonidentity registration')
  center=[sum(r)/F(len(V))for r in zip(*V,strict=True)]
  H=[H[0],add(H[1],lin(H[2:],center)),*H[2:]]
  E=eye(len(center))
  corners=[tuple(x-y for x,y in zip(row,center))for row in V]
  width=[max(map(abs,col))for col in zip(*corners)]
 need(positive(H[0])==1,'unnormalized sign')
 return H,width,corners,dict(raw_signs=S,reg=reg,center=center,edges=E,fields=list(map(packed,H)),width=width)
def derive(H,width,corners):
 d,base,*cols=H;n=len(cols);need(n in(3,4),'ambient dimension');q=val(d,1,1);c=[val(f,1,1)/q for f in cols]
 need(val(base,1,1)==5*q and all(not val(f,0,0)for f in cols+[base]),'task endpoints')
 grad=[coef(base,1-i,i)/coef(d,0,0)for i in (0,1)]
 need(base==mul(d,lin([u,v],grad)) and grad==[3,2],'base family')
 mu=grad[1]/sum(grad)
 deriv=lambda f,i:sub(mul(der(f,i),d),mul(f,der(d,i)))
 dirs=[(1,0),(0,1),(-mu,1-mu)]
 ps=[[lin([deriv(f,0),deriv(f,1)],r)for f in cols]for r in dirs]
 lip=[max(magnitude(lin(row,z),mul(d,d))for z in corners)for row in ps]
 need(all(a>b for a,b in zip(grad,lip)),'corner not certified')
 m=basis(SimpleNamespace(cols=cols,box=width,d=d,base=base,c=c,n=n,mu=mu,lip=lip))
 # Standard nuisance unit: the image has max |Y|=1/100. No effect on e.
 scale=100*max(abs(dot(m.W[1],z))for z in corners)
 need(scale>0,'auxiliary scale')
 m.W[1]=[x/scale for x in m.W[1]];m.forms[1]=sc(m.forms[1],scale);m.N=sc(m.forms[1],-1)
 m.corners=[[dot(row,t)for row in m.W]for t in corners]
 need(all(lin(m.forms,w)==p for p,w in zip(cols,zip(*m.W))),'basis reconstruction')
 rank=rank_test(m)
 need(rank['minimum_arc_rank'] in (2,3),'rank unresolved')
 if m.R:need(rank['zero_solution'] or rank['linear_inconsistent'],'rank not certified')
 return m,rank
