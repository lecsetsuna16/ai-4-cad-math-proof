"""Decode headers and rebuild both linear stages from 1D piecewise interpolation.
Cross-check source network and response wires. Does not import design or map generation."""
from Audit33 import *
from Receive33 import sites,reply
from math import comb
def cell(X,x):return next((i for i in range(len(X)-1)if X[i]<=x<=X[i+1]))
def interp(k,v,t):
 i=cell(k,t);return v[i]+(t-k[i])*(v[i+1]-v[i])/(k[i+1]-k[i])
def area(a,b,c):
 x,y=a;u,v=b;g,h=c
 return (u-x)*(h-y)-(v-y)*(g-x)
def image(M,x):
 answer=set()
 for p,q in M:
  a,b,c=p;r=area(*p)
  t=(area(x,b,c)/r,area(a,x,c)/r,area(a,b,x)/r)
  if min(t)<0:continue
  answer.add(tuple(sum(e*f for e,f in zip(t,U))for U in zip(*q)))
 assert len(answer)==1
 return answer.pop()
def norm(p,q):
 g=area(*p)
 assert g>0
 m=[((p[(i+1)%3][1]-p[(i+2)%3][1])/g,(p[(i+2)%3][0]-p[(i+1)%3][0])/g)for i in range(3)]
 return max(sum(abs(sum(x*y for x,y in zip(k,z)))for z in zip(*m)) for k in zip(*q))
def chart(A,header):
 slots=sites(header)
 assert A['land']==slots
 X=sorted({Z,O}|{x for (x,y),w in slots})
 Y=sorted({Z,O}|{y for (x,y),w in slots})
 T=sorted({Z,O}|{x for _,(x,y)in slots})
 assert len(X)==len(T)
 assert all(X.index(a)==T.index(u)for (a,b),(u,v)in slots)
 def at(s,x,y):
  if s==0:return [x if y in (0,1) else T[X.index(x)],y]
  r=sorted([(Z,Z),(O,O)]+[(b,v) for (a,b),(u,v) in slots if u==x])
  return [x,interp([z[0]for z in r],[z[1]for z in r],y)]
 limits=[]
 for s,V in enumerate((X,T)):
  exp=[]
  for i,j in product(range(1,len(V)),range(1,len(Y))):
   a=[V[i-1],Y[j-1]];b=[V[i],Y[j-1]];c=[V[i],Y[j]];d=[V[i-1],Y[j]]
   for p in [[a,b,c],[c,d,a]]:exp.append([p,[at(s,*x)for x in p]])
  M=A['stages'][s]
  assert M==exp and sum(area(*q)for p,q in M)==2
  limits.extend([max(norm(p,q)for p,q in M),max(norm(q,p)for p,q in M)])
 assert [limits[0]*limits[2],limits[1]*limits[3]]==A['upper']and max(A['upper'])<=16
 for p,q in slots:
  assert image(A['stages'][1],image(A['stages'][0],p))==tuple(q)
  assert image([(v,u)for u,v in A['stages'][0]],image([(v,u)for u,v in A['stages'][1]],q))==tuple(p)
def deBoor(t,d,K,P):
 assert len(K)==len(P)+d+1
 k=max(i for i in range(d,len(P))if K[i]<=t)
 V=[p[:]for p in P[k-d:k+1]]
 for h in range(1,d+1):
  for j in range(d,h-1,-1):
   x=k-d+j;m=(t-K[x])/(K[k+j-h+1]-K[x])
   V[j]=[(1-m)*p+m*q for p,q in zip(V[j-1],V[j])]
 return V[d]
def net(N,x,y):
 A=N['poles']
 return deBoor(x,4,N['x_knots'],[deBoor(y,3,N['y_knots'],A[i:i+4])for i in range(0,len(A),4)])
def surface(N,p,s,u,v):
 W,x,y,r,*z=net(N,*p)
 assert W>0 and [x/W,y/W]==[a*100000 for a in p]
 return (eval0(z[:5],s,u,v)+z[-1]*s*s)/W
def structural(d,N,j):
 K=sorted(set(N['x_knots']))
 assert K==sorted([0,1,d['crest']]+[u+w*l for u,l,*_ in d['pieces']for w in [-1,1]])
 assert N['x_knots']==[0]+[p for t in K for p in [t]*4]+[1] and N['y_knots']==[0]*4+[1]*4
 assert all(t[0]>0 and len(t)==10 for t in N['poles'])
 centers=sorted(d['pieces'])
 for l,h in zip(K,K[1:]):
  for a,b in product(range(5),range(4)):
   x=l+(h-l)*F(1+2*a,10);y=F(2*b+1,8)
   Q,*r=raw(d,x,y)
   ref=3200*(x-H)**2+1300*(y-H)**2
   E=[Q,Q*x*100000,Q*y*100000,Q*ref]
   if j:
    V=[max(Z,1-((x-c)/w)**2)**2 for c,w,*_ in centers]
    m=1-sum(V);u,v,z=V
    E.extend([Q*t for t in [5*m,m+u+v,u+z,v+z,0,2*z]])
   else:E.extend(r+[Z])
   assert net(N,x,y)==E
def main():
 d=read('Dev33.json')[0]
 mesh=read('Shell33.json')
 for j,N in enumerate(mesh):structural(d,N,j)
 packet=json.loads(Path('Packet33.json').read_text(encoding='utf8'))
 data=json.loads(Path('Charts33.json').read_text(encoding='utf8'))
 policy=read('Policy33.json')
 for i,A in enumerate(data):
  stream=packet[i];c=A.pop('header')
  assert stream['header']==c
  chart(parse(A),c)
  Q=[p for a,p in sites(c)]
  assert reply(stream,[])['registered']==Q[0] and reply(stream,[2])['registered']==Q[-1]
  if not i:
   assert Q==read('Choice33.json')[0][-1]['plan'][:3]
   for p in product(range(-6,7),repeat=3):
    assert reply(stream,p[:2])['registered']==Q[1]
    assert reply(stream,p)['result']==('pass'if sum(p)<=5 else 'reject')
  else:
   assert [Q[0],Q[-1]]==policy['outer']and Q[1:-1]==policy['middle']
   for x,y,a,*rest in policy['table']:
    r=reply(stream,[x,y])
    if a=='read':
     assert r['registered']==Q[1+rest[0]]
     for k in range(-6,7):
      assert reply(stream,[x,y,k])['result']==('pass'if k<=rest[1]else'reject')
    else:assert r['result']==a
  print('PASS raw net, exact PL and decoder',i,len(c),len(stream['rule']))
 for g in read('Audit33.json')['runs'][0]['nominal'],read('Audit33.json')['runs'][0]['limit']:
  assert g['sum'][0]<=5<g['sum'][1]
 # Negative control, same grid and support. Direct net check at centers.
 Q=[(f[0],y)for f,y in zip(sorted(d['pieces']),[F(1,4),F(1,8),F(1,8)])]
 for s in [Z,O,H]:
  val=[surface(mesh[1],x,s,-s,-s)for x in Q]
  assert val==[Z,Z,2*s*s-2*s]
 print('PASS negative at the peak coordinates of each local mode')
if __name__=='__main__':main()
