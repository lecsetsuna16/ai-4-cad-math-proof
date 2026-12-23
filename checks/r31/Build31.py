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
  if variant in ('compiled','six'):
   a,y=cuts
   face(0,(O,a,O,y),[[(O,O),(a,O),(a,y),(O,y)]])
   face(0,(a,A,O,y),[[(a,O),(A,O),(A,y),(a,y)],Lhole])
   extra=[(a,y)]
  face(0,(O,A,y,H),[[(O,y),*extra,(A,y),(A,H),rr,3,bb,2,ll,(O,H)]]+([]if y else [Lhole]))
  stop=F(7,9) if variant=='six'else A
  face(0,(O,A,H,stop),[[(O,H),ll,1,tt,0,rr,(A,H),(A,stop),(O,stop)]])
  if stop<A:face(0,(O,A,stop,A),[[(O,stop),(A,stop),(A,A),(O,A)]])
  sp=([(A,stop)]if stop<A else [])+[(A,H)]+([(A,y)]if y else [])
 face(1,(A,F(2),O,A),[[(A,O),(F(2),O),(F(2),F(3,4)),(F(7,4),F(3,4)),(F(7,4),A),(A,A),*sp]])
 rng.shuffle(faces)
 return dict(units='um',frame=100000,latent='one common simplex',orientation='up',vertices=nodes,edges=edges,faces=faces)

def main():
 cases=[]
 for variant,c in product(('whole','compiled','six'),(H,F(3,8))):
  cases.append(shell(c,variant,[F(24),F(20)],F(5000),[F(1,16)]*3,(F(1,66),F(456,2093)),prior('locked'),31+len(cases)))
 dump('Shells31.json',cases)
 print('B-rep(s): faces,edges,vertices',[(len(x['faces']),len(x['edges']),len(x['vertices']))for x in cases])
if __name__=='__main__':main()
