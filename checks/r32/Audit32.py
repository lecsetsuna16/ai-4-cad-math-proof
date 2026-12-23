"""Independent certificates. No search module, interval-at-endpoints oracle or chart module.
Full real-source check via two-variable elimination over unions of open/closed strips.
"""
from itertools import product,combinations_with_replacement
from fractions import Fraction as F
from pathlib import Path
from math import floor,ceil,comb
import sys,json
def parse(x):
 if type(x)==dict:return {k:parse(v)for k,v in x.items()}
 if type(x)==list:return list(map(parse,x))
 if type(x)==str:
  try:return F(x)
  except ValueError:return x
 return x
def read(f):return parse(json.loads(Path(f).read_text(encoding='utf8')))
def write(f,o):Path(f).write_text(json.dumps(o,default=str,indent=1),encoding='utf8')
if not __debug__:raise ValueError('assertions required')
H=F(1,2);O=F(1);Z=F(0)
def round0(u):
 n=u.numerator;d=u.denominator
 q=n//d
 return q+int(2*(n-q*d)>d or 2*(n-q*d)==d and q%2==1)
def checkmodel(d):
 l=d['limit'];m=d['gamma']
 assert 0<m<l<H and min(1+d['g'],1+d['h'],1+d['q'])>0
 assert 0<=d['rho_um']<100000/2**d['b']
 assert d['eta_nm']>=0 and min(d['A'],d['D'],d['T'])>0
 for y in [0,1]:
  Q=1+d['q']*y
  g=d['A']*(1+d['g']*y)*O/Q
  h=d['T']*(1+d['h']*y)*O/Q
  assert 2*d['D']>4*l*g+3*h
  assert 5-l-d['D']-l*g-h>-3
 # old registration cannot receive an extra free reading. physical peak x=1,y=1/4.
 assert max(d['centers'])+d['radius']<1
def inner(d,r):
 g=max(1,(O+d['g'])/(O+d['q']))*d['A']*d['gamma']
 h=min(1,(O+d['h'])/(O+d['q']))*d['T']
 assert r*r*d['D']+d['gamma']+r**4*g<H
 assert min(h*u**3-g*u**4 for u in (O,r))>=d['gamma']
def legal(d,x,y,cs=None):
 r=F(d['rho_um']+d['reserve_um'],100000)
 if min(y,x,2-x,1-y,abs(H-y))<=r:return False
 if not (x-r>F(3,16)or x+r<F(1,20)or y-r>F(3,16)):return False
 if not (x+r<F(7,4)or y+r<F(3,4)):return False
 for c in d['centers'] if cs==None else cs:
  a=min(max(c,x-r),x+r);b=min(max(H,y-r),y+r)
  if (a-c)**2+(b-H)**2<=d['radius']**2:return False
 return True
def plane(d,x,y):
 # Homogeneous polynomial on a physical rectangle.
 w=1+d['q']*y;u=x-1
 return ((5-d['D']*u*u)*w,w+d['A']*u**4*(1+d['g']*y),d['T']*u**3*(1+d['h']*y),w)
def corners(d,q):
 r=F(d['rho_um'],100000)
 x,y=q
 X=[x-r,x+r]+([O]if x-r<=1<=x+r else [])
 return [plane(d,i,j) for i,j in product(X,[y-r,y+r])]
def span(M,s,t,e):
 A=[(v+a*s+b*t)/w for v,a,b,w in M]
 return min(A)-e,max(A)+e
def rng(M,s,t,e):
 a,b=span(M,s,t,e)
 return range(round0(a),round0(b)+1)
def line1(C):
 lo,hi,l,h=-O*2,O*2,False,False
 for a,c,k in C:
  if a==0:
   if c<0 or (k and c==0):return
  elif a<0:
   r=c/a
   if r>lo:lo,l=r,k
   elif r==lo:l=l or k
  else:
   r=c/a
   if r<hi:hi,h=r,k
   elif r==hi:h=h or k
 if hi>lo or hi==lo and not(l or h):return (lo+hi)/2
def eliminate(L):
 # a*s+b*t <= c, strict when k. Combine lower/upper t then recover t.
 P=[e for e in L if e[1]>0];N=[e for e in L if e[1]<0]
 W=[(a,c,k)for a,b,c,k in L if not b]
 for (a,b,c,k),(u,v,w,h) in product(P,N):W.append((u*b-a*v,w*b-c*v,k or h))
 s=line1(W)
 if s is None:return
 t=line1([(b,c-a*s,k)for a,b,c,k in L])
 assert t!=None
 return s,t
def region(e,w,lo,hi,l=False,h=False):
 return [(O,Z,hi,h),(-O,Z,-lo,l),(Z,O,O,False),(Z,-O,O,False)]
def box(d,n):
 m=d['gamma'];w=d['limit']
 return region(0,w,*[(-w,-m),(-m,Z,True,False),(Z,m,True,True),(m,w)][n])
ACTIONS=[{'pass'},{'pass','review'},{'review','reject'},{'reject'}]
def bands(M,e,n):
 # Endpoints can come from different corners of a connected scalar image.
 strict=n%2==1
 return [[(a,b,(n+H+e)*w-v,strict)for v,a,b,w in M],
         [(-a,-b,v-(n-H-e)*w,strict)for v,a,b,w in M]]
def systems(L,groups):
 z=eliminate(L)
 if z==None:return
 if not groups:return z
 for h in groups[0]:
  v=systems(L+[h],groups[1:])
  if v:return v
def find(d,hist,j,eta=None):
 e=F(d['eta_nm'],1000) if eta==None else eta
 data=[(corners(d,q),n)for q,n in hist]
 gates=[]
 for M,n in data:
  # Monotone in |x-1| on either side. Keep only extreme x for each y.
  assert M[0][2]*M[2][2]>0
  a,b=bands(M,e,n)
  if M[0][2]<0:gates.extend([a[:2],b[2:]])
  else:gates.extend([a[2:],b[:2]])
 z=systems(box(d,j),gates)
 if z:assert all(n in rng(M,*z,e)for M,n in data)
 return z
def status(d,hist,eta=None):
 L=[0,3]if d['contract']=='hard'else range(4)
 out={}
 for j in L:
  v=find(d,hist,j,eta)
  if v:out[j]=v
 return out
def treecheck(d,tree,b):
 leaves=[]
 def walk(tr,h,possible):
  if isinstance(tr,str):
   assert all(tr in ACTIONS[j]for j in possible)
   leaves.append(dict(path=h,label=tr,witnesses=possible))
   return
  q=tr['q'];x,y=q
  assert legal(d,x,y) and all((a*2**b).denominator==1 for a in q)
  M=corners(d,q);W=d['limit'];e=F(d['eta_nm'],1000)
  V=[rng(M,s,t,e)for s,t in product((-W,W),(-O,O))]
  low=min(v.start for v in V);hi=max(v.stop for v in V)
  for k in range(low,hi):
   a=h+[(q,k)]
   f=status(d,a)
   if not f:continue
   assert str(k)in tr['children'],(a,f)
   walk(tr['children'][str(k)],a,f)
 walk(tree,[],status(d,[]))
 assert leaves
 return leaves
def enlarged(n):
 for x in range(1,2*n):
  for y in range(1,n):yield F(x,n),F(y,n)
def coarse(d,b):
 s,t=-d['gamma'],d['gamma']if d['contract']=='hard' else F(1,100000)
 e=F(d['eta_nm'],1000)
 A=[]
 for q in enlarged(2**b):
  V=corners(d,q)
  k=set(rng(V,s,Z,e)).intersection(rng(V,t,Z,e))
  assert k
  A.append(min(k))
 return dict(s1=s,s2=t,t=0,b=b,size=len(A),codes=A)
def lower(d):
 # Independent direct use of the 84 sources. Make a pair mask and all reply masks.
 Y=list(product([-d['gamma'],Z,F(1,100000),d['gamma']],[F(i,10)for i in range(-10,11)]))
 n=len(Y);cross=[(i,j)for i in range(n)for j in range(i+1,n)if not ACTIONS[i//21]&ACTIONS[j//21]]
 E=F(d['eta_nm'],1000);full=(1<<len(cross))-1
 masks=set();branches=set()
 for q in enlarged(16):
  V=corners(d,q)
  # Include x=1 too. Its nominal and uncertain codes are constant 5.
  X=[set(rng(V,*z,E))for z in Y]
  P=tuple(sorted(set(frozenset(k for k,v in enumerate(X)if t in v)for t in set.union(*X)),key=lambda s:tuple(sorted(s))))
  branches.add(P)
  a=sum(1<<k for k,(i,j)in enumerate(cross)if X[i]&X[j])
  masks.add(a)
 assert all(x&y&z for x,y,z in combinations_with_replacement(masks,3))
 # Every first query has some legal reply leaving every second query vulnerable.
 bad=[]
 for tree in branches:
  good=False
  for r in tree:
   e=sum(1<<k for k,(i,j)in enumerate(cross)if i in r and j in r)
   if all(e&y for y in masks):
    good=True;bad.append(len(r));break
  assert good
 return dict(sources=len(Y),cross=len(cross),confusion_masks=len(masks),reply_splits=len(branches),triples=comb(len(masks)+2,3))
def ladder(d,cert,subset=False):
 N=2**cert['depth'];E=F(cert['pm'],10**6)
 M={p:corners(d,p)for p in enlarged(N)if not subset or legal(d,*p,[H])}
 assert {tuple(r['q'])for r in cert['attacks']}=={q for q in M if q[0]!=1}
 for q,v in M.items():
  if q[0]==1:
   assert all(list(rng(v,s,t,E))==[5] for s,t in product([-d['limit'],d['limit']],[-1,1]))
 cache={};count=0
 for a in cert['attacks']:
  p=tuple(a['q']);k=a['reply'];covered=set()
  for u,v in a['pairs']:
   assert max(abs(u),abs(v))<=1
   if (u,v)not in cache:
    z={}
    for q,V in M.items():
     both=set(rng(V,-d['gamma'],u,E))&set(rng(V,d['gamma'],v,E))
     if both:z[q]=both
    cache[u,v]=z
   z=cache[u,v];assert k in z[p]
   covered.update(z);count+=1
  assert len(covered)==len(M)
 return dict(all_first=len(M),all_second=len(M),pairs=count,distinct=len(cache),pm=cert['pm'])
def sharp(d,pts):
 data=read('Sharp32.json');rad,t=data['ties'][0];s=-d['gamma'];e=data['code']
 assert rad*10**6==data['attack']['pm']and e==[4,2]
 # Independently evaluate ALL x,y corners, affine supports in the nuisance. Each pair
 # of inequalities combined with positive cancellation weights forces eta >= rad.
 X,Y=[corners(d,p)for p in pts]
 bounds=[]
 for (a,g,h,w),(b,i,j,v) in product(X,Y):
  assert h<0<j
  bound=(j*((e[0]-H)*w-a-g*s)-h*((e[1]-H)*v-b-i*s))/(j*w-h*v)
  assert bound>=rad
  bounds.append(bound)
 assert min(bounds)==rad and -1<=t<=1
 for k,M in zip(e,(X,Y)):
  assert span(M,s,t,rad)[1]==k-H and k in rng(M,s,t,rad)
  assert k in rng(M,-s,-H,Z)
 assert 0<F(116623,1000000)-rad<F(1,1000000)
 return dict(bound=rad,t=t,weights_tested=len(bounds),lower=ladder(d,data['attack']))
def main():
 ds=read('Dev32.json');trees=read('Tree32.json');sol=read('Results32.json')
 z={}
 for i in [0,1]:
  checkmodel(ds[i]);inner(ds[i],sol[i]['cut'])
  z[i]=dict(leaves=treecheck(ds[i],trees[i],3+i),coarse=coarse(ds[i],2+i))
  print('PASS leaves',i,len(z[i]['leaves']),max(len(x['path'])for x in z[i]['leaves']))
 z['lower']=lower(ds[1]);print(z['lower'])
 z['ladder']=ladder(ds[0],read('Ladder32.json'));print(z['ladder']);assert z['ladder']['pm']==sol[0]['eta_pm']+1
 # Hard optimum at the selected pair on the 1 pm ladder. Produce a collision on the next rung.
 A=sol[0]['xy'];e=F(sol[0]['eta_pm'],10**6)
 hits=[]
 for u,v in product(range(-4,7),repeat=2):
  h=[(A[0],u),(A[1],v)]
  a=status(ds[0],h,e)
  assert len(a)<2
  r=status(ds[0],h,e+F(1,10**6))
  if len(r)==2:hits.append([h,r])
 assert len(hits)==1 and [k for q,k in hits[0][0]]==[4,2]
 z['sharp']=sharp(ds[0],A)
 print('PASS sharp',z['sharp'])
 z['first_failure']=hits[0];print(hits[0])
 write('Actual32.json',z)
if __name__=='__main__':main()
