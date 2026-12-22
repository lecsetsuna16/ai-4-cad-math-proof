"""R22/R23 control-field supplement. Python standard library only.
Usage: python -B Review23.py [checks_directory] [Review-23.json]
All decisions use integers and fractions. No project modules or precomputed
basis evaluations, truth labels, generated charts or solver are imported."""
import gzip,json,sys,hashlib
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import comb,lcm,isqrt
if not __debug__:raise RuntimeError('enable assertions')
root=Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).resolve().parent
evidence=Path(sys.argv[2])if len(sys.argv)>2 else root/'Review-23.json'
def read(f):
 with gzip.open(root/(f+'.json.gz'),'rt',encoding='utf8')as fp:return json.load(fp)
def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))
def scale(x):
 h=lcm(*(v.denominator for v in x))
 return [int(v*h)for v in x],h
def solve(L,B):
 T=[a+b for a,b in zip(L,B,strict=True)]
 n=len(L)
 for j in range(n):
  i=next(k for k in range(j,n)if T[k][j])
  T[i],T[j]=T[j],T[i];d=T[j][j];T[j]=[v/d for v in T[j]]
  for k in range(n):
   a=T[k][j]
   if a and k!=j:T[k]=[v-a*u for u,v in zip(T[j],T[k])]
 return [v[n:]for v in T]
def basis(geom,t):
 d,n,wrap,K=geom;K=list(map(F,K));x=K[d]+t*(K[-1-d]-K[d])
 # Build every basis function, quotienting periodic indices only at the end.
 b=[F(int((a<=x<c)if t!=1 else (a<x<=c)))for a,c in zip(K,K[1:])]
 for r in range(1,d+1):
  b=[((x-K[i])*b[i]/(K[i+r]-K[i])if K[i+r]>K[i]else 0)+
     ((K[i+r+1]-x)*b[i+1]/(K[i+r+1]-K[i+1])if K[i+r+1]>K[i+1]else 0)
     for i in range(len(b)-1)]
 if not wrap:assert len(b)==n
 y=[sum(b[i::n]) for i in range(n)]
 assert min(y)>=0 and sum(y)==1
 return y
def bern(n,t):return [comb(n,i)*t**i*(1-t)**(n-i)for i in range(n+1)]
def modes(V):
 J=[j for j in range(19)if j not in (7,13)]
 H=solve([[a[j]for j in J]for a in V],[[-a[7],-a[13]]for a in V])
 H.insert(7,[F(1),F(0)]);H.insert(13,[F(0),F(1)])
 for ell,(a,b) in enumerate(H):
  w=[a*y-b*x for x,y in H]
  m=max(map(abs,w));assert m>0
  z,D=scale([x/m for x in w]);assert z[ell]==0 and max(map(abs,z))==D
  assert all(dot(scale(r)[0],z)==0 for r in V)
  yield z,D
def restrict(T,dirn,side):
 if dirn:T=list(zip(*T))
 if side:T=T[::-1]
 R=[];n=len(T)-1
 while T:
  R.append([[v<<(len(T)-1)for v in z]for z in T[0]])
  T=[[[a+b for a,b in zip(x,y)] for x,y in zip(r,s)]for r,s in zip(T,T[1:])]
 if side:R.reverse()
 return list(zip(*R))if dirn else R
def net(P,W,T):
 H=[[w]+[w*x for x in p]for p,w in zip(P,W)]
 h=lcm(*(x.denominator for p in H for x in p))
 H=[[int(h*x)for x in p]for p in H]
 D=lcm(*(v.denominator for r in T for v in r))
 R=[]
 for i in range(7):
  for j,b in enumerate(T):
   z=[int(v*D)for v in b]
   a=comb(6,i)*comb(10,j)
   R.append((i,j,[a*dot(z,t)for t in zip(*H[i*19:i*19+19])]))
 return R
def cover(vgeom,cert,X,W,Q,V):
 # Recover the degree-10 v Bernstein coefficients on both true spans by
 # polynomial interpolation. Directly multiply homogeneous nets in nm.
 K=list(map(F,vgeom[3]));sp=sorted({(v-K[10])/(K[-11]-K[10]) for v in K[10:-10]})
 assert len(sp)==3 and sp[0]==0 and sp[-1]==1
 acc=set(cert['tree']);assert len(acc)==len(cert['tree'])
 bound=F(cert['upper'])
 def walk(A,path):
  if path in acc:
   acc.remove(path)
   for row in A:
    for w,x,y,z in row:
     assert w>0 and (x*x+y*y+z*z)*bound.denominator**2<=(w*bound.numerator)**2
   return
  axis,={r[len(path)]for r in acc if r.startswith(path)}
  assert axis in 'uv'
  for k in range(2):walk(restrict(A,axis=='v',k),path+axis+str(k))
 nodes=[F(i,10)for i in range(11)]
 for s,(l,r)in enumerate(zip(sp,sp[1:])):
  T=solve([bern(10,t)for t in nodes],[basis(vgeom,l+t*(r-l))for t in nodes])
  assert all(min(row)>=0 and sum(row)==1 for row in T)
  Z=[[[0]*4 for _ in range(21)]for _ in range(13)]
  for (i,j,a),(k,p,b) in product(net(X,W,T),net(Q,V,T)):
   y=Z[i+k][j+p];y[0]+=a[0]*b[0]
   for t in (1,2,3):y[t]+=a[t]*b[0]-a[0]*b[t]
  h=lcm(*(comb(12,i)*comb(20,j) for i,j in product(range(13),range(21))))
  for i,row in enumerate(Z):
   for j,z in enumerate(row):
    for k in range(4):z[k]*=h//(comb(12,i)*comb(20,j))
  walk(Z,str(s))
 assert not acc
def check(c,PUB,extra,ledger):
 h=c['id'];job=PUB['jobs'][h];g=PUB['geo'][job['geom']]
 G=job['G'];wg=job['W'];M=c['tau_nm'];H=c['H'];poles=c['poles']
 assert hashlib.sha256(json.dumps([G,wg,g['T']],separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==h
 assert M==job['t']*1000 and G[:3]==['B',M//1000,M*6//5000]
 ug,vg=G[3:5];assert ug[:3]==[6,7,0] and vg[:3]==[10,19,1]
 assert len(set(ug[3]))==2 and g['periodic']==[False,True]
 wire,=g['T'][4];edges=[[(F(a,w),F(b,w))for a,b,w in e]for e in wire]
 t=edges[0][0][1];corners=[(0,t),(1,t),(1,0),(1,1),(0,1),(0,0),(0,t)]
 assert -F(1,1000)<t<=0 and edges==[corners[i:i+2]for i in range(6)]
 B=extra[h]['B'];assert H==B['prefix']+[[B['i'],B['received']]]
 assert len(H)==5 and H[:4]==[[s['ix'],s['y']]for s in ledger['jobs'][h]['B']['steps']]
 S=[G[2]*1000*s for s in (F(63,50),F(63,50),F(5000,3969))]
 Q=[[(a+F(z%2,2))*S[0],(b+F(z%2,2))*S[1],F(z,2)*S[2]]for a,b,z in G[5]]
 W=[F(p[0],10**17)for p in poles];assert len(W)==133 and max(W)==1 and min(W)>0
 X=[[a+F(d,10**9)for a,d in zip(q,p[1:],strict=True)]for q,p in zip(Q,poles,strict=True)]
 V=[];groups={}
 for w,(e,b)in zip(W,wg[2],strict=True):
  d=F(2)**(e-job['b']);v=d*((1<<job['b'])+b)
  assert v-d/(4 if b==0 else 2)<w<v+d/2
  V.append(v);groups.setdefault(v,[]).append(w)
 assert job['D']==0 and any(max(z)-min(z)>v/(1<<30)for v,z in groups.items())
 rho=[[abs(a-b)/s for a,b,s in zip(p,q,S)]for p,q in zip(X,Q)]
 assert all(max(x)<F(1,2)and sum(x)<F(3,4)for x in rho)
 assert F(c['upper'])<=M-F(1,4)
 cover(vg,c,X,W,Q,V)
 menu=g['addresses'];U=sorted({a for a,b in menu});Y=sorted({b for a,b in menu})
 assert len(U)==len(Y)==17 and set(product(U,Y))==set(map(tuple,menu))
 assert all(basis(ug,F(u,65536))==bern(6,F(u,65536))for u in U)
 R=[basis(vg,F(y,65536))for y in Y]
 N=list(modes(R))
 # Full homogeneous numerators for each updated axis, including all 133 poles.
 G0=[[w]+[w*y for y in x]for w,x in zip(W,X)]
 Z=lcm(*(z.denominator for q in G0 for z in q))
 A=[[int(v*Z) for v in q]for q in zip(*G0)]
 def prepare(u,v):
  assert 0<u<1 and 0<v<1
  B=scale([x*y for x,y in product(basis(ug,u),basis(vg,v))])[0]
  D=dot(B,A[0]);D0=dot(B,V);assert D>0 and D0>0
  s0=[sum(b*w*x[k]for x,b,w in zip(Q,B,V))/D0 for k in range(3)]
  d=[F(dot(B,a),D)-q for a,q in zip(A[1:],s0)]
  return B,D,s0,d
 initial=[]
 for k,r in H:
  p=prepare(*(F(x,65536)for x in menu[k]));initial.append((p,r))
  assert list(map(round,p[3]))==r
 v0=F(c['v']);wins=[[],[],[]];margin=F(1,4)
 for i in range(7):
  u=F(1,65536)if i==0 else F(65535,65536)if i==6 else F(i,6)
  shots=[prepare(u,v)for v in [v0,1-v0]]
  for omitted,(z,D) in enumerate(N):
   for k in range(3):
    def room(j):
     r=rho[19*i+j]
     return min(F(1,2)-r[k],F(3,4)-sum(r))*S[k]*W[19*i+j]
    head=min(room(j)*D/abs(f)for j,f in enumerate(z)if f)
    step=(head*99//100)
    assert 0<step<head and z[omitted]==0
    # Test both signs. Only one row and one axis change.
    def evalaxis(p,a):
     B,m,s0,d=p
     return F(dot(B,a),D*m)-s0[k]
    good=False
    for sign in (1,-1):
     fresh=[d*D for d in A[1+k]]
     for j in range(19):fresh[19*i+j]+=Z*step*sign*z[j]
     for p in shots:
      y=evalaxis(p,fresh)
      val=sum(x*x for x in p[3])-p[3][k]**2+y*y
      if val>(M+margin)**2:
       for prev,r in initial:
        w=evalaxis(prev,fresh)
        assert w==prev[3][k] and round(w)==r[k]
       wins[k].append(val);good=True;break
     if good:break
    assert good,(M,i,omitted,k)
 assert all(len(z)==133 for z in wins)
 print('PASS',M,'nm, anchor <=',c['upper'],'leaves',len(c['tree']),
       'minima XYZ (lower nm)',[isqrt(int(min(x)*10**18))/10**9 for x in wins])
def main():
 cases=json.loads(evidence.read_text(encoding='utf8'))
 assert [x['tau_nm']for x in cases]==[5000,50000]
 inp=read('Public-20'),read('Extra-21'),read('Ledger-21')
 for c in cases:check(c,*inp)
 print('PASS 798 alternatives, 3990 history replays; all old ideal positions by V nullspace.')
if __name__=='__main__':main()
