"""Second proof route, using millimetre source coordinates, earlier public-patch
coefficient products, direct Cox-de Boor in both directions and 19-row collocation.
Does not import Lab24, Pool25, Pair25, Reject25, Pilot24, Verdict24, or SciPy.
"""
from Audit23 import *
import gzip,json
from math import isqrt
import Grid24 as gd
if not __debug__:raise ValueError('enable assertions')
def check(k):
 F1=gd.get('Pair-25.json')[k];body=gd.get('Cubes-23.json')[k]
 j,g,X,W=anchor(body);_,_,H,K=base(body['summary']['id'])
 M=j['t']*1000;assert F1['tau']==M
 N=65536; old=gd.load('Free-25.json.gz')[str(M)]
 assert list(map(F,old['W']))==W
 A=[K[1][7]*v for v in K[1]];B=[K[0][13]*v for v in K[0]]
 kd=gd.get('Kernel-22.json')[str(M)]
 def sign(V):return 1 if sum(a*V[i] for i,a in axis(j['G'][4],F(kd['uv'][1])*N).items())>0 else -1
 P1=gd.get('Pairs-24.json')[k+2]
 d=[F(dot(row,P1['times1e8']),10**23)for row in body['L9']]
 Z=[[x,y+(sign(B)*d[2*(n//19)]*B[n%19]+sign(A)*d[2*(n//19)+1]*A[n%19])/W[n],z]for n,(x,y,z)in enumerate(X)]
 sameH(j,g,H,Z,W)
 def true(i,l):return at_q(j,g,Z,W,[F(i,N),F(l,N)])[0]
 H0=dict(zip(map(tuple,g['addresses']),[list(map(F,x))for x in old['old']]))
 assert len(H0)==289 and all(true(*q)==v for q,v in H0.items())
 def basis(h,t):
  a=axis(j['G'][h+3],t)
  return [a.get(i,F(0))for i in range((7,19)[h])]
 def xy(i,l):return gd.lift(basis(0,i),basis(1,l))
 # Direct 17+2 reconstruction of a single horizontal coordinate u=i/N.
 (i,l,r),(i2,m,s)=F1['rows'];z=F1['evaluate_v'];assert i==i2 and l!=m
 oldX=sorted({q[0]for q in H0})[::2][:7]; oldY=sorted({q[1]for q in H0})
 wu=gd.mm([basis(0,i)],gd.inv([basis(0,u)for u in oldX]))[0]
 fy=[dot(basis(1,l),A)for l in oldY]
 assert not any(fy) and not any(dot(basis(1,l),B)for l in oldY)
 wv=gd.mm([basis(1,z)],gd.inv([basis(1,v)for v in oldY+[l,m]]))[0]
 # W f has degree <=6 in u only after adding the decoded surface back.
 def src(u,v,f):
  y=at(g,[u,v],*dec(j))[0]
  return [dot(xy(u,v),W)*(b+10**6*a)for a,b in zip(y,f)]
 mid=[gd.mm([wu],[src(u,v,H0[u,v])for u in oldX])[0]for v in oldY]
 den=dot(xy(i,z),W)
 f=gd.mm([wv],mid+[src(i,l,r),src(i,m,s)])[0]
 t=at(g,[i,z],*dec(j))[0]
 eps=(abs(wv[-2])*dot(xy(i,l),W)+abs(wv[-1])*dot(xy(i,m),W))/(2*den)
 low=sum(max(0,abs(y/den-10**6*x)-eps)**2 for x,y in zip(t,f))
 report=gd.get('Pool-25.json')[k]
 assert F(isqrt(int(low*10**18)),10**9)==F(report['lower_two'])>M
 log=gd.load('Tracelocal-24.json.gz')[2*k+1]['log']
 history={(int(F(a)*N),int(F(b)*N)):v for _,_,a,b,v in log}
 assert len(history)==len(log)==report['observations']and history[i,l]==r and history[i,m]==s
 for (u,v),rr in history.items():
  assert list(map(round,true(u,v)))==rr
  a=dot(basis(1,v),A);b=dot(basis(1,v),B)
  assert b and (116<=100*a/b<=121 or 204<=100*a/b<=211)
 u,v,d,t=report['outside_one']
 assert (u,v)not in history and list(map(round,true(u,v)))==d
 assert sum(max(0,abs(x)-F(1,2))**2 for x in d)>=F(t)**2>M*M
 u,v,t=report['bad_witness'];a=true(u,v)
 assert dot(a,a)>=F(t)**2>(M+F(1,4))**2
 # Direct product check with a different splitting order. Round analysis-only
 # control poles to 1e-16 mm, charge a whole 1e-8 nm to the enclosure.
 def walk(T,level=0):
  L=F(M)-F(1,4)-F(1,10**8)
  if all(w>0 and (x*x+y*y+d*d)*(10**6*L.denominator)**2<=(L.numerator*w)**2 for r in T for w,x,y,d in r):return 1
  assert level<60
  return sum(walk(half(T,int(level%2==0),r),level+1)for r in (0,1))
 counts=[]
 for e in (116,121,204,211):
  Y=[]
  for n,xyz in enumerate(Z):
   v=[0,145,0]if not k else [0,530,0] if n<114 else [0,520,521]if e<200 else [-1400,245,1646]
   w=(100*A[n%19]-e*B[n%19])/(10**8*W[n])
   Y.append([s+a*w for s,a in zip(xyz,v)])
  sameH(j,g,H,Y,W);room(j,Y,W)
  V=[[F(round(a*10**16),10**16)for a in row]for row in Y]
  counts.append(sum(walk(homogeneous(j,T,V,W))for _,T in g['charts']))
 print(M,'nm | strict margin, pool lower bound, 17+2 interpolation, one fresh point OK | pass leaves',counts,flush=True)
if __name__=='__main__':
 for k in range(2):check(k)
