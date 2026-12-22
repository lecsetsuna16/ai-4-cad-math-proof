"""Finite 16-bit protocol. Doubles only propose locations; every accepted cut
is checked from exact public/past data with rational outward rounding."""
from Pilot24 import *
import numpy as np
from time import perf_counter
unit=10**8
def mat7(x):
 return np.array([[comb(6,i)*t**i*(1-t)**(6-i)for i in range(7)]for t in x])
def pool(P,j,radius):
 c=P.c;x,y=[int(q*N)for q in anchor[j]]
 u=np.arange(max(1,x-radius),min(N,x+radius+1));v=np.arange(max(1,y-radius),min(N,y+radius+1))
 A=mat7(u/N);B=np.array(P.c.C[int(y>=32768)],float)
 z=float(c.seam);v1=(v/N-z)/(1-z)if y>=32768 else v/N/z
 assert np.min(v1)>0 and np.max(v1)<1
 C=np.array([[comb(10,i)*t**i*(1-t)**(10-i)for i in range(11)]for t in v1])@B
 def calc(Q):return A@np.array(Q,float).reshape(7,19)@C.T
 w=calc(P.W);d=calc(c.D)
 val=np.stack([(calc(a)/w-calc(b)/d).ravel()for a,b in zip(zip(*P.S.A),zip(*P.S0.A))])
 U=A@np.linalg.inv(mat7(np.array(U7)/N));V=C@np.array(P.G,float)
 W=np.array(P.Wa,float).reshape(2,7)
 Y=U[:,j%7,None]*V[None,:,j//7]*W[j//7,j%7]/w
 er=(abs(U)@W.T@abs(V).T)/w-abs(Y)
 y0=Y.ravel()
 keep=np.where(y0>.75)[0]
 slope=y0[keep];xc=val[:,keep]
 z0=(np.floor(xc)+.5-xc)/slope
 pad=.5*er.ravel()[keep]/slope
 return [(int(u[i//len(v)]),int(v[i%len(v)])) for i in keep],z0,pad
def exact(P,q,j,a):
 r=P.leverage(q);k=r[j]
 if k<=0:return None
 v=P.pred(q)[a];m=v//1
 # Quantizer boundary m+1/2. Other 13 unknowns may be anywhere in their original cells.
 shift=(m+half-v)/k;rad=(sum(map(abs,r))-k)/(2*k)
 l=((shift-rad)*unit)//1;h=-((-(shift+rad)*unit)//1)
 return [int(q[0]*N),int(q[1]*N),m,l,h]
def make(P,width,radius=24):
 tree=[];stats=[]
 for j in range(14):
  ids,z0,pad=pool(P,j,radius)
  for a in range(3):
   t=z0[a];cache={};peak=0;depth=0
   def branch(lo,hi,k):
    nonlocal peak,depth
    depth=max(depth,k)
    if hi-lo<=width[a]:
     peak=max(peak,hi-lo);return None
    if k>=12:return 'open'
    target=(lo+hi)/(2*unit)
    i=int(np.argmin(abs(t-target)+pad))
    if i not in cache:cache[i]=exact(P,uv(ids[i]),j,a)
    x=cache[i]
    if x is None or not lo<x[3]<=x[4]<hi:return 'open'
    p=branch(lo,x[4],k+1);r=branch(x[3],hi,k+1)
    if p=='open'or r=='open':return 'open'
    return [*x,p,r]
   cut=branch(-unit//2,unit//2,0)
   stats.append([j,a,depth,len(cache),peak]);tree.append(cut)
 return tree,stats
def play(tree,S):
 I=[[-unit//2,unit//2]for _ in tree]
 todo=tree[:];run=1
 while any(todo):
  run+=1
  for i,x in enumerate(todo):
   if x is None:continue
   assert x!='open'
   q=uv(x[:2]);r=S.ask(q,'local',run)
   if r[i%3]<=x[2]:I[i][1]=x[4];todo[i]=x[5]
   else:I[i][0]=x[3];todo[i]=x[6]
 return I,run
