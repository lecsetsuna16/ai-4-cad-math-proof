"""Exact checks of the stronger N15 obstructions. Uses earlier geometry helpers.
No search or calls to R22 witness/coverage generators. See NetReplay22 for a
second implementation of point evaluation, with no imports from this project."""
from Check21 import read,axis,report,Audit
from Audit20 import U,check_geo,half,at,dec
from fractions import Fraction as F
from itertools import product,combinations
from math import isqrt,comb,lcm
from pathlib import Path
import json,csv
P=Path(__file__).parent
def get(f):return json.loads((P/f).read_text(encoding='utf8'))
def norm2(v):return sum(x*x for x in v)
def src(j,x,s,shift=(0,0,0)):
 a=x['after']['anchor'];b=x['after']['rays'][0]['end'];assert a[1]==b[1]
 Q,V=dec(j)
 W=[c*(1+((1-s)*k+s*l)/(1<<44))for c,k,l in zip(V,a[0],b[0])]
 X=[[e+F(d*j['t'],1000<<36)+r/10**6 for e,d,r in zip(q,p,map(F,shift))]for q,p in zip(Q,a[1])]
 return X,W
def xyzcode(j,x):
 scale=[F(63,50),F(63,50),F(5000,3969)]
 a=[p*1000/(j['G'][2]*s)for p,s in zip(x,scale)]
 n=[round(v)for v in a]
 flag=sum(abs(t-i)for i,t in zip(n,a))>F(3,4)
 if flag:n=[round(t-F(1,2))for t in a]
 return [n[0],n[1],2*n[2]+int(flag)]
def legit(j,X,W):
 groups={}
 assert max(W)==1 and min(W)>0 and not j['D']
 for i,z in enumerate(W):
  assert xyzcode(j,X[i])==j['G'][5][i]
  e,r=j['W'][2][i];d=F(2)**(e-j['b']);M=d*((1<<j['b'])+r)
  assert M-d/(2 if r else 4)<z<M+d/2 and z<=1
  groups.setdefault(M,[]).append(z)
 assert any(max(x)-min(x)>v/(1<<30)for v,x in groups.items())
def homogeneous(j,table,X,W):
 # Four-vector coefficients WITHOUT projection, common scale. Direct product of
 # true and decoded pole pairs with differences accumulated before division.
 wden=lcm(*(a.denominator for a in W))
 den=lcm(*(v.denominator for p in X for v in p),j['unit'])
 H=[int(a*wden) for a in W];V=[x[1]for x in j['w']]
 Y=[[int(t*den)for t in p]for p in X];Q=[[v*(den//j['unit'])for v in p]for p in j['X']]
 m=len(table)-1;n=len(table[0])-1
 T=[[[0]*4 for _ in range(2*n+1)]for _ in range(2*m+1)]
 data=[(i,r,k,t)for i,row in enumerate(table)for r,l in enumerate(row)for k,t in l]
 for i,r,k,t in data:
  for l,p,b,v in data:
   c=T[i+l][r+p];w=t*H[k]*v*V[b];c[0]+=w*den
   for h in range(3):c[h+1]+=w*(Y[k][h]-Q[b][h])
 z=lcm(*(comb(2*m,i)for i in range(2*m+1)))*lcm(*(comb(2*n,i)for i in range(2*n+1)))
 return [[[t*(z//(comb(2*m,i)*comb(2*n,k)))for t in v] for k,v in enumerate(r)]for i,r in enumerate(T)]
def coverage(j,g,X,W,cert):
 leaves=set(cert['leaves']);assert len(leaves)==len(cert['leaves'])
 q=F(cert['upper_nm']);x=q.numerator**2;y=(q.denominator*10**6)**2
 def walk(T,path):
  if path not in leaves:
   assert any(z.startswith(path)for z in leaves)
   for b in range(2):walk(half(T,(len(path)-1)%2,b),path+str(b))
  else:
   leaves.remove(path)
   assert all(w>0 and (a*a+b*b+c*c)*y<=w*w*x for r in T for w,a,b,c in r)
 for i,(_,table)in enumerate(g['charts']):walk(homogeneous(j,table,X,W),str(i))
 assert not leaves
def solve(A,B):
 n=len(A)
 assert all(len(a)==n for a in A)
 M=[a+b for a,b in zip(A,B)]
 for i in range(n):
  t=max(range(i,n),key=lambda r:abs(M[r][i]));M[t],M[i]=M[i],M[t]
  assert M[i][i]
  d=M[i][i];M[i]=[x/d for x in M[i]]
  for k in range(n):
   if k!=i and M[k][i]:M[k]=[v-M[k][i]*e for v,e in zip(M[k],M[i])]
 return [a[n:]for a in M]
def proof_modes(j,g,item):
 # Rebuild matrix directly from extracted tensor coefficients, including alias sums.
 X,Y=item['distinct_u'],item['distinct_v'];p,q=item['pivots']
 assert set(product(X,Y))==set(map(tuple,g['addresses'])) and len(X)==len(Y)==17
 assert len(j['X'])==7*19 and j['G'][3][1]==7 and j['G'][4][1]==19
 R=[]
 for y in Y:
  t=F(y,65536)
  box,table=next((b,T)for b,T in g['charts']if F(b[2])<=t<=F(b[3]))
  u=(t-F(box[2]))/(F(box[3])-F(box[2]))
  v=[F(0)]*19
  for a,b in enumerate(table[0]):
   for i,h in b:v[i%19]+=h*u**a*(1-u)**(10-a)
  R.append([a/sum(v)for a in v])
 base=[i for i in range(19) if i not in (p,q)]
 K=solve([[r[i]for i in base]for r in R],[[-r[p],-r[q]]for r in R])
 K.insert(p,[F(1),F(0)]);K.insert(q,[F(0),F(1)])
 assert all(abs(a*d-b*c)<=1 for (a,b),(c,d) in combinations(K,2))
 V=axis(j['G'][4],F(item['uv'][1])*65536)
 vec=[]
 for a,b in K:
  v=[a*d-b*c for c,d in K]
  if sum(v[i]*x for i,x in V.items())<0:v=[-x for x in v]
  m=max(map(abs,v));assert m>0
  v=[t/m for t in v];vec.append(v)
  assert all(sum(x*y for x,y in zip(v,r))==0 for r in R)
 u=[axis(j['G'][3],r)for r in X[::2][:7]]
 solve([[v.get(i,F(0))for i in range(7)]for v in u],[[F(int(r==c))for r in range(7)]for c in range(7)])
 return vec
def at_q(j,g,X,W,uv):
 u=[F(v)*65536 for v in uv];x,A=at(g,u,X,W);y,_=at(g,u,*dec(j))
 return [10**6*(a-b)for a,b in zip(x,y)],A
def verify():
 trials=0;regions=0;points=0;counts=0
 V=read('Extra-21');raw=get('Regression-22.json');samples=get('Kernel-22.json')
 for m,item in samples.items():
  h=item['id'];j=U['jobs'][h];g=U['geo'][j['geom']];M=int(m)
  check_geo(j,g,h);B=V[h]['B'];r=raw[str(j['t'])]
  assert r['id']==h and B['prefix']+[[B['i'],B['received']]]==item['H']==r['H']
  assert r['uv']==item['uv'] and len(item['H'])==5
  # One-period rectangle with the two connector extensions retraced at the seam.
  wire,=g['T'][4]
  e=[[tuple((F(a,z),F(b,z))) for a,b,z in arc]for arc in wire]
  corners=[e[0][0],(1,e[0][0][1]),(1,0),(1,1),(0,1),(0,0),e[0][0]]
  assert e==[corners[i:i+2]for i in range(6)] and -F(1,1000)<corners[0][1]<=0
  assert all(F(1,1000)<F(t)<1-F(1,1000)for t in item['uv'])
  z1,z2=[src(j,B,F(s))for s in r['parameters']]
  for X,W in [z1,z2]:legit(j,X,W)
  coverage(j,g,*z1,r['upper']);regions+=len(r['upper']['leaves'])
  assert F(r['upper']['upper_nm'])<M<F(r['bad_lower_nm'])
  assert norm2(at_q(j,g,*z2,item['uv'])[0])>=F(r['bad_lower_nm'])**2
  modes=proof_modes(j,g,item)
  for name in ['wide','row','thin']:
   s=item[name];X,W=src(j,B,F(s['s']),s['shift_nm'])
   legit(j,X,W);gamma=F(s['gamma_nm'])
   coverage(j,g,X,W,s['good_certificate']);regions+=len(s['good_certificate']['leaves'])
   assert F(s['good_certificate']['upper_nm'])<=M-gamma
   for i,r0 in item['H']:
    uv=[F(x,65536)for x in g['addresses'][i]]
    assert [round(v)for v in at_q(j,g,X,W,uv)[0]]==r0
   v,A=at_q(j,g,X,W,item['uv'])
   assert tuple(v)==tuple(map(F,s['witness_nm']))
   keys=set()
   for a in s['alternatives']:
    i,l,r=a['row'],a['omitted'],a['axis'];step=F(a['step_nm'])
    assert modes[l][l]==0
    keys.add((i,l,r))
    ids=range(133)if i=='all'else range(19*i,19*i+19)
    y=v[:]
    for b in ids:
     z=X[b][:];d=step*modes[l][b%19]/W[b]
     z[r]+=d/10**6
     assert xyzcode(j,z)==j['G'][5][b]
     y[r]+=d*A[b]
    assert norm2(y)>=F(a['lower_nm'])**2 and F(a['lower_nm'])>M+gamma
    trials+=1
   if name!='wide':assert keys==set(product(range(7),range(19),range(3)))
   else:
    a=s['alternatives'][0];assert a['row']=='all' and len(keys)==1
    Y=[p[:] for p in X]
    for i,z in enumerate(Y):z[a['axis']]+=F(a['step_nm'])*modes[a['omitted']][i%19]/(10**6*W[i])
    for q in g['addresses']:
     # Direct pointwise equality, no division needed since denominators coincide.
     L=axis(j['G'][3],q[0]);R=axis(j['G'][4],q[1])
     assert sum(u*v*W[19*i+l]*(Y[19*i+l][a['axis']]-X[19*i+l][a['axis']])for i,u in L.items()for l,v in R.items())==0
     points+=1
  print('PASS exact code, chart rank, continuous covers, alternatives',m,flush=True)
 print('PASS',trials,'new alternatives,',regions,'cover leaves,',points,'zero vector differences')
if __name__=='__main__':verify()
