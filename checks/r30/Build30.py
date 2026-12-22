"""Synthetic open shell writer. No validation logic or sample judgements."""
from Exact30 import *
import random
def tensor(window,side,alpha,K,w,scale):
 x0,x1,y0,y1=window;dx=x1-x0;dy=y1-y0
 def coef(i,j,n,m):
  return F(comb(i,n)*comb(j,m),comb(4,n)*comb(3,m))
 def power(i,j,a,b):
  X=x0-side;Y=y0
  return sum((comb(a,n)*comb(b,m)*X**(a-n)*dx**n*Y**(b-m)*dy**m*coef(i,j,n,m)
             for n in range(a+1) for m in range(b+1)),O)
 out=[]
 for i,j in product(range(5),range(4)):
  cache={}
  def mon(a,b):
   if (a,b)not in cache:cache[a,b]=power(i,j,a,b)
   return cache[a,b]
  def bump(a,b):return 4*(mon(a+1,b+1)-mon(a+2,b+1)-mon(a+1,b+2)+mon(a+2,b+2))
  den=lambda a,b:mon(a,b)+(w-1)*bump(a,b)
  out.append([scale*t for t in [den(0,0),100000*(den(1,0)+side*den(0,0)),100000*den(0,1),alpha*den(2,0),K*w*bump(0,0)]])
 return out
def edge3(p,side,alpha,K,w):
 x,y,d=p;t=minus(x,times(side,d))
 B0=times(4,t,minus(d,t),y,minus(d,y));G=plus(times(d,d,d,d),times(w-1,B0))
 return [times(100000,x,d,G),times(100000,y,d,G),plus(times(alpha,t,t,G),times(K*w,B0,d,d)),times(d,d,G)]
def local_curve(p,win):
 x,y,h=p;l,r,b,t=win
 return [times(A/(r-l),minus(x,times(l,h))),times(A/(t-b),minus(y,times(b,h))),h]
def shell(c,variant,K,alpha,L,cuts,weights,seed):
 rng=random.Random(seed);edges={};byKey={};nodes=[];faces=[]
 weight=list(weights);rng.shuffle(weight)
 def vertex(z):
  if z not in nodes:nodes.append(z)
  return nodes.index(z)
 def face(side,box,paths):
  l,r,b,t=box
  win=box if rng.getrandbits(1)==0 else (r,l,t,b)
  k=K[side];height=alpha if side else O
  scale=F(rng.randint(1,12),rng.randint(1,6))
  rings=[]
  for path in paths:
   ring=[]
   for a,z in zip(path,path[1:]+path[:1]):
    if type(a)==int:continue
    if type(z)==int:key=('arc',z);p=arc(c,z);sgn=-1
    else:
     start,end=sorted([a,z]);key=('line',start,end);sgn=1 if start==a else -1;p=line(start,end)
    if key not in byKey:
     tag='e'+str(rng.randrange(10**8))
     byKey[key]=tag
     edges[tag]=dict(ends=[vertex(endpoint(p,j))for j in (0,1)],plane=p,
         xyz=[edge3(p,side,height,k,w[side])for w in weight])
    ring.append([byKey[key],sgn,local_curve(p,win)])
   j=rng.randrange(len(ring));rings.append(ring[j:]+ring[:j])
  faces.append(dict(register=win,loops=rings,net=[tensor(win,side,height,k,w[side],scale) for w in weight]))
 Lhole=list(reversed(trim_points(L)))
 rr,bb,ll,tt=(c+R,H),(c,H-R),(c-R,H),(c,H+R)
 # Integers inserted before vertices denote a clockwise quarter from the preceding point.
 if variant=='whole':
  circle=[rr,3,bb,2,ll,1,tt,0] # last tag closes to first
  face(0,(O,A,O,A),[[(O,O),(A,O),(A,A),(O,A)],circle,Lhole]);sp=[]
 else:
  y=O;extra=[]
  if variant=='compiled':
   a,y=cuts
   face(0,(O,a,O,y),[[(O,O),(a,O),(a,y),(O,y)]])
   face(0,(a,A,O,y),[[(a,O),(A,O),(A,y),(a,y)],Lhole])
   extra=[(a,y)]
  face(0,(O,A,y,H),[[(O,y),*extra,(A,y),(A,H),rr,3,bb,2,ll,(O,H)]]+([]if y else [Lhole]))
  face(0,(O,A,H,A),[[(O,H),ll,1,tt,0,rr,(A,H),(A,A),(O,A)]])
  sp=[(A,H)]+([(A,y)]if y else [])
 face(1,(A,F(2),O,A),[[(A,O),(F(2),O),(F(2),F(3,4)),(F(7,4),F(3,4)),(F(7,4),A),(A,A),*sp]])
 rng.shuffle(faces)
 return dict(units='um',frame=100000,latent='one common simplex',orientation='up',vertices=nodes,edges=edges,faces=faces)
def randL(rng):
 return [F(rng.randint(15,19),256),F(rng.randint(15,19),256),F(rng.randint(10,14),256)]
def main():
 import sys
 from Gates30 import compile_cuts
 test='--frozen'in sys.argv
 rng=random.Random(301907 if test else 240583)
 pack=[];key=[]
 for run in range(2 if test else 1):
  # The synthetic menu search is run on support parameters only, before the source or trim is chosen.
  K=[F(24),F(20)];cuts=compile_cuts(K)['cuts']
  L=randL(rng) if test else [F(1,16)]*3
  height=rng.choice((F(3100),F(6250),F(8300)))if test else F(5000)
  for c in (H,F(3,8)):
   for k in ['locked','opposite','product','safe','touch']+(['cross','exact']if test else []):
    for mode in ['whole','half','compiled']:
     w=prior(k)
     # extra input-only lift: permutation and an interior convex combination as a redundant layer
     if run and mode=='compiled':w.append(tuple((a+3*b)/4 for a,b in zip(w[0],w[-1])))
     pack.append(shell(c,mode,K,height,L,cuts,w,rng.randrange(10**9)))
     key.append([run,c,k,mode])
 order=list(range(len(pack)));rng.shuffle(order)
 dump('Input30.json'if test else 'Dev30.json',[pack[i]for i in order])
 dump('Key30.json'if test else 'DevKey30.json',[key[i]for i in order])
 print('generated',len(pack),'registered shells')
if __name__=='__main__':main()
