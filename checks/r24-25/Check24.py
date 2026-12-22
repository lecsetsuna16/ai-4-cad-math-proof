"""Independent sharp bounds on fixed-design costs and the pilot interpolation
norm. Does not call the R24 crossing selector, phase or fixed-design generator.
Uses R22/R23's separate homogeneous chart checker and rational collocation."""
from Audit23 import *
from Bound24 import lebesgue
from Grid24 import Frame,oldU,U7,anchor,mm,inv,bern
from Pilot24 import cardinal
def split(G):
 n=len(G)-1
 return [[[sum(comb(i,t)*A[t][k]for t in range(i+1))/(2**i) for k in range(len(G[0]))]for i in range(n+1)][::1-2*b] for b,A in [(0,G),(1,G[::-1])]]
def maxnet(M,r):
 for _ in range(r):M=[x for s in M for x in split(s)]
 return max(sum(map(abs,x))for row in M for x in row)
def fixed(b,ci,up):
 j,g,X,W=anchor23(b);M=j['t']*1000
 _,_,H,K=base(b['summary']['id'])
 c=Frame(M).norm();q=get('Frames-24.json')[str(M)]
 assert H==c.H and j['G']==q['G'] and j['D']==q['D'] and j['W']==q['W']and g['T']==q['T'] and g['addresses']==q['menu']
 assert ci['M']==M and ci['max_x']==2
 assert [r[0]for r in c.K]==[e*K[1][7]for e in K[1]]
 assert [r[1]for r in c.K]==[e*K[0][13]for e in K[0]]
 K0=[r[0]for r in c.K]
 for t in c.Y:
  assert sum(x*K0[k]for k,x in axis(c.vg,t*65536).items())==0
 beta=F(ci['alpha_millionth'],10**6)
 assert ci['min_fixed_at_1e7']==int(beta*10**7)
 y0=ci['max_y'];assert y0 in [14,36]
 ss=F(1,10000)
 # Independent check from the physical centre, including the end of the y interval.
 for x,y in product((0,2),(0,y0)):
  Z=[[a+K0[k%19]*x/(W[k]*10**6),b+K0[k%19]*y/(W[k]*10**6),z]for k,(a,b,z)in enumerate(X)]
  sameH(j,g,H,Z,W)
  uv=[F(1,65536),F(11,25)if M==5000 else F(17,40)]
  if y:
   p,_=at_q(j,g,Z,W,uv)
   assert p[0]>0 and K0[7]>0 and c.k(uv[1])[0]>0 and dot(p,p)>(M+ss)**2
 def walk(T,a,k):
  assert k<30
  z=max(abs(x[0])for x in a)/min(W)
  if z<F(1,10):
   bound=M-ss-z*(1+y0)
   low=min(x[0]for x in a);high=max(x[0]for x in a)
   def inside(t):return all(w>0 and (x*x+y*y+d*d)*(t.denominator*10**6)**2<=(t.numerator*w)**2 for r in T for w,x,y,d in r)
   if inside(M-F(21,100)):
    if inside(bound):return 1
    dx=[F(x*10**6,w)for row in T for w,x,y,d in row]
    if all(r*s>beta*M for r,s in product((min(dx),max(dx)),(low,high))):return 1
  return sum(walk(half(T,1,i),h,k+1)for i,h in enumerate(split(a)))
 counts=[]
 for s,(_,T)in enumerate(g['charts']):
  a=[[z[0]] for z in c.F[s]]
  counts.append(walk(homogeneous(j,T,X,W),a,0))
 L=lebesgue([F(x,65536)for x in U7],6)[0]
 Z=cardinal(c,[anchor[0][1],anchor[-1][1]])
 assert L*maxnet([mm(t,Z)for t in c.C],4)<F(232,100)
 # Independently check the sup and the mass inequality at p=13..16 using
 # oversampling a 1D function and the variation bound for degree-d Bernstein.
 from math import prod
 a=[F(i,1000)for i in [1000,-1825,2204,-1787,954,-316,55]]
 t=F(-43,100)if M==5000 else F(-465,1000)
 z=[t*x+y for x,y in c.K];v=F(11,25)if M==5000 else F(17,40)
 y=[e/dot(z,c.v(v))for e in z]
 B=[[[dot(p,y)]for p in T]for T in c.C]
 sup=maxnet([[[e]for e in a]],6)*maxnet(B,6)/min(W)
 assert F(98,100)/(F(24,10**8)*sup)>up['prehistory_lower']-1
 # Univariate exact absolute sums via direct binomial evaluation with integer spans.
 def levels(A,l,h,p):
  n=2**p;d=len(A)-1
  w=lcm(*(x.denominator for x in A));C=[int(x*w)*comb(d,i)for i,x in enumerate(A)]
  u=lcm(l.denominator,h.denominator,n)
  c0=int(l*u);c1=int(h*u);step=u//n
  start=(c0+step-1)//step;end=c1//step
  total=0
  for i in range(start,end+1):
   v=step*i-c0;b=c1-step*i
   total+=abs(sum(x*v**j*b**(d-j) for j,x in enumerate(C)))
  return F(total,(c1-c0)**d*w)
 for p in [13,14,15,16]:
  u=levels(a,F(0),F(1),p)
  vv=sum(levels([x[0]for x in h],l,r,p)for h,l,r in zip(B,c.bounds,c.bounds[1:]))
  mass=F(24,10**8)*u*vv/min(W);r=up['costs'][str(p)]
  assert mass<=F(str(r['phase_mass_ceiling'])) and r['obstruction']==(mass<F(98,100))
 print('PASS',M,'fixed subdomains',counts,'pilot bound and grid masses',flush=True)
if __name__=='__main__':
 from Audit23 import anchor as anchor23
 for b,q,v in zip(get('Cubes-23.json')[:2],get('Fixed-24.json'),get('Phase-24.json'),strict=True):fixed(b,q,v)
