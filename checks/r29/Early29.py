"""Independent compact atlas audit. Does not import search, oracle, or either control script.
Uses integer addresses/true quantized coefficients (including the C1 residual).
"""
from fractions import Fraction as F
from itertools import combinations,product
from math import gcd
from collections import Counter
from pathlib import Path
import json
D=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('use with assertions')
N=32768;Q=2**34;G=F(1,10**7)
def load(n):return json.loads((D/'old'/n).read_text(encoding='utf8'))
def hand():
 K=13;R=6;s=F(3636,10**7)
 H=[];E=[];A=[]
 for i,c,n in [(1024,F(1,10),5041),(7089,F(9,10),24655)]:
  H.extend([[i,[c-s,c-s]],[i+n,[c+s,c+s]]])
  A.append(dict(I=i,C=n,t=5*c,ends=[[c-s,c-s],[c+s,c+s]]))
  # Directly price disturbances in f, using (u,v)=(S-2d/5,S+3d/5).
  # u(2-u-v)-2S(1-S) = ((3/5)S-4/5)d + 2d^2/25
  Z=F(6,8000*N);t=c+s
  E.append(((F(1,10)+F(1,100)*(t+F(2,5)*Z+F(4,5)))*Z+F(262,100*Q))/min(2*x*(1-x)for x in (c-s,t)))
 return dict(K=K,shift=R,mu=F(2,5),beta=F(1,8000),centers=[[0,[0,0]],*H,[N,[1,1]]],bands=A,
             common=[[0,0],[0,0]],guard=sum(E)+G/1000)
def plan(name):
 if name=='manual':return hand()
 return load('Plans-28.json')[name]['winner']
def det(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
def map_norm(a,b):
 # Barycentric gradients, independent of a two-by-two solver.
 h=det(*a)
 x=[(a[(i+1)%3][1]-a[(i+2)%3][1])/h for i in range(3)]
 y=[(a[(i+2)%3][0]-a[(i+1)%3][0])/h for i in range(3)]
 return max(abs(sum(z*w for z,w in zip(r,x)))+abs(sum(z*w for z,w in zip(r,y)))for r in zip(*b))
def embedding(T):
 # No crossings or positive-length coincidences except common edges.
 count=Counter();z=F(0)
 for t in T:
  a=det(*t);assert a>0;z+=a
  for i,p in enumerate(t):
   assert min(p)>=0 and max(p)<=1
   count[p,t[(i+1)%3]]+=1
 assert z==2 and max(count.values())==1
 outer={((0,0),(1,0)),((1,0),(1,1)),((1,1),(0,1)),((0,1),(0,0))}
 assert {e for e in count if e[::-1]not in count}==outer
 for (a,b),(c,d)in combinations({tuple(sorted(t))for t in count},2):
  if len({a,b,c,d})<4:continue
  if max(a[0],b[0])<min(c[0],d[0]) or max(c[0],d[0])<min(a[0],b[0]):continue
  if max(a[1],b[1])<min(c[1],d[1]) or max(c[1],d[1])<min(a[1],b[1]):continue
  assert det(a,b,c)*det(a,b,d)>0 or det(c,d,a)*det(c,d,b)>0
def audit_geom(name):
 P=plan(name);k=P['K'];sh=P['shift'];s=k//2;bt=F(P['beta']);mu=F(P['mu'])
 knots={a:tuple(map(F,h))for a,h in P['centers']}
 assert knots[0]==(0,0) and knots[N]==(1,1)
 for t in P['bands']:
  i,j=t['I'],t['I']+t['C']
  assert s<i<j<N-s and [list(knots[i]),list(knots[j])]==[list(map(F,q))for q in t['ends']]
 for b in (s,N-s):
  a=max(y for y in knots if y<b);c=min(y for y in knots if y>b)
  knots[b]=tuple((x*(c-b)+z*(b-a))/(c-a)for x,z in zip(knots[a],knots[c]))
 ids=sorted(knots)
 def pair(i,r):
  # Assemble from chart coordinates xi*N and signed integer offset j-i.
  return ((F(k*i-sh*r,N*k),F(k*i+(k-sh)*r,N*k)),
   (knots[i][0]-mu*bt*r/N,knots[i][1]+(1-mu)*bt*r/N))
 pairs=[];UL=(0,1);LR=(1,0)
 for a,b in zip(ids,ids[1:]):
  p,r=pair(a,-min(a,N-a,s)),pair(a,min(a,N-a,s))
  x,y=pair(b,-min(b,N-b,s)),pair(b,min(b,N-b,s))
  for triple in [(p,x,y),(r,p,y),(r,y,(UL,UL)),(x,p,(LR,LR))]:
   both=tuple(zip(*triple))
   if len(set(both[0]))==3:pairs.append(both)
   else:assert len(set(both[1]))==2
 assert len(pairs)==26
 U,V=zip(*pairs)
 embedding(U);embedding(V)
 assert all(x==y for f,g in pairs for x,y in zip(f,g)if 0 in x or 1 in x)
 L=max(map_norm(a,b)for a,b in pairs);J=max(map_norm(b,a)for a,b in pairs)
 assert max(L,J)<=10000
 if name!='manual':assert (L,J)==(F(P['forward']),F(P['inverse']))
 return L,J
def even(num,d):
 a,b=divmod(num*Q,d)
 return a+int(2*b>d or (2*b==d and a%2))
def all_edges(name,scales):
 # m is a lattice fraction. Re-expand from the task coordinates, with
 # the noisy directions restored and the gains at the rounded address.
 P=plan(name);K=P['K'];R=K//2;w=P['shift'];beta=F(P['beta']);mu=F(P['mu'])
 assert gcd(w,K)==1 and mu==F(2,5) and beta>0 and K%2==1
 C=name in ('C1','C2');ampl=10**13;S=10**15
 (x0,x1),(z0,z1)=[[int(F(x)*ampl)for x in pair]for pair in P['common']]
 # exact min of 1 + x1*Z + z1*W on the transformed four-dimensional box
 lam=ampl
 if C:
  # floor outwards
  lam=ampl-(max(abs(x1),abs(z1))+99)//100
 assert lam>0
 assert F(P.get('Y',F(1,100)))==F(1,100)
 assert all(F(n,ampl)==F(r) for p,nn in zip(P['common'],((x0,x1),(z0,z1))) for r,n in zip(p,nn))
 # Independent sentinels from all corners of the unexpanded source box.
 if C:
  for a,b,c,d0 in product((-1,1),repeat=4):
   y=a-b+c-d0;z=a+b-c-d0;w0=a-b-c+d0
   assert 100*abs(y*ampl-x0*z-z0*w0)<=400*ampl+x1*z+z1*w0
 Z=[];M=[];lohi=[];ns=[];sent=[];loose=[]
 phases={w*r%K:r for r in range(-R,R+1)}
 dt=5*beta.denominator*N
 for h,band in enumerate(P['bands']):
  width=band['C']*K;ns.append(width+1)
  (a,b),(c,d)=[[int(F(x)*ampl)for x in pair]for pair in band['ends']]
  assert all(F(t,ampl)==F(x)for t,x in zip([a,b,c,d],sum(band['ends'],[])))
  scale=ampl*width;den=dt*scale;worst=jump=0;ma=0;mi=10**19;weaker=0;weakk=None
  t=int(2*F(band['t']));assert t%2==1
  for k in range(width+1):
   r=phases[k%K];i=band['I']+(k-w*r)//K;j=i+r
   X=(K-w)*i+w*j
   assert 0<i<N and 0<j<N and X==K*band['I']+k and abs(j-i)*K<=min(X,N*K-X,R*K)
   A=a*width+(c-a)*k;B=b*width+(d-b)*k
   # New physical protocol: native coordinate rounded once before the physical rounding.
   def through(x,s):
    a,b=s
    z=even(b*x,a*den+(b-a)*x)
    return even(a*z,b*Q+(a-b)*z)
   u=through(A*dt-2*r*beta.numerator*scale,scales[0])
   v=through(B*dt+3*r*beta.numerator*scale,scales[1])
   assert 0<u<Q and 0<v<Q and 4*v>=u
   md=2*A*(2*scale-A-(A if C else B))
   mn=(6*A+4*B-t*scale)*scale
   assert md>0
   if k:
    assert mn*pd>pn*md
    jump=max(jump,1+(mn*pd-pn*md)*S//(md*pd))
   else:begin=F(mn,md)
   pn,pd=mn,md
   # Actual coefficient of -Y is positive after changing its sign.
   m=u*(2*Q-u-(u if C else v));assert m>0
   basis=(6*u+4*v-t*Q)*(Q//2)
   # Common denominator for (offset-m, residual_Z, residual_W).
   if not C:
    eps=(10*abs(basis*md-mn*m)+abs(v-u)*Q*md)*S//(10*m*md)
   else:
    L0=(3*Q+u)
    num=(v*L0-4*u*Q)*Q
    # p = num / (L0*m), r = (u/Q)p + [C1]*v*(Q-v)/(16 Q^2)
    er1=abs(basis*md-mn*m)
    er2=abs(num*md*ampl-(x0*md+x1*mn)*L0*m)
    er3=abs(16*u*num*Q*md*ampl + (v*(Q-v)*L0*m*md*ampl if name=='C1'else 0)
            -(z0*md+z1*mn)*16*Q*Q*L0*m)
    eps=(1600*Q*Q*L0*ampl*er1+max(16*Q*Q*er2,er3))*S//(1600*Q*Q*L0*m*md*lam)
    if name=='C1':
     boxeps=(1600*Q*Q*L0*ampl*er1+16*Q*Q*er2+er3)*S//(1600*Q*Q*L0*m*md*lam)
     if boxeps>=weaker:weaker=1+boxeps;weakk=k
   worst=max(worst,1+eps)
   mi=min(mi,u*Q*S//m);ma=max(ma,1+u*Q*S//m)
  if name=='C1':loose.append([weakk,F(weaker,S)])
  Z.append(F(worst,S));M.append(F(jump,S));lohi.append([F(mi,S),F(ma,S)])
  sent.append(min(-begin,F(pn,pd))-F(1,100))
 gain=(lohi[1][0]-lohi[0][1])*F(ampl,2*ampl-lam)
 need=sum(Z)
 # Any guard between the open limits is valid. Recompute the published
 # setting only after both bounds are known.
 ceiling=min(sent[1],G*gain-need-sum(M))
 guard=F(P['guard'])
 if name=='manual':
  assert guard==F(load('R27_shear15.json')['guard'])
 assert sent[0]>0
 passed=need<guard<ceiling
 assert ns[0]-1<=2**16

 return dict(passed=passed,loose_support_same_lambda=loose,name=name,count=ns,eps=Z,width=M,gain=gain,guard=guard,minimum=need,maximum=ceiling,
             radius=(need+sum(M)+guard)/gain)

def main():
 bank=[]
 plans=json.loads((D/'Answers29.json').read_text(encoding='utf8'))
 labels=json.loads((D/'StudyKey29.json').read_text(encoding='utf8'))
 for i,(f,k)in enumerate(labels):
  if k!='all':continue
  name=['B','C1','C2'][f]
  raw=plans[i]['intrinsic']
  assert raw['chart']==plan(name)
  scales=[(F(r).numerator,F(r).denominator)for j,r in raw['reg']]
  a=all_edges(name,scales);a.update(i=i,scales=scales)
  print(name,a['passed'],float(a['minimum']),float(a['guard']),float(a['radius']),flush=True)
  bank.append(a)
 (D/'Early29.json').write_text(json.dumps(bank,default=str,indent=1),encoding='utf8')
if __name__=='__main__':main()
