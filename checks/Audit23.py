"""Check the lower bound without importing the generator, proposals, LAPACK or SciPy.
Build V from extracted patches, rebuild the source code, and check each control box
and every witness with integer/rational arithmetic."""
from Audit22 import *
from functools import lru_cache
def save(f,obj):
 (P/f).write_text(json.dumps(obj,indent=1,default=str)+'\n',encoding='utf8')
def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))
def tree(j,g,X,W,L,q):
 todo=set(L);assert len(todo)==len(L)
 def check(T,p):
  if p in todo:
   todo.remove(p)
   for row in T:
    for w,a,b,c in row:
     assert w>0 and (a*a+b*b+c*c)*(10**6*q.denominator)**2<=(q.numerator*w)**2
   return
  a,={v[len(p)]for v in todo if v.startswith(p)}
  assert a in 'uv'
  for k in range(2):check(half(T,int(a=='v'),k),p+a+str(k))
 for i,(_,A)in enumerate(g['charts']):check(homogeneous(j,A,X,W),str(i))
 assert not todo
@lru_cache(None)
def base(h):
 j=U['jobs'][h];M=j['t']*1000;g=U['geo'][j['geom']]
 check_geo(j,g,h)
 a=get('Kernel-22.json')[str(M)];assert a['id']==h
 wire,=g['T'][4]
 edges=[[(F(x,s),F(y,s))for x,y,s in r]for r in wire]
 t=edges[0][0][1]
 corners=[(0,t),(1,t),(1,0),(1,1),(0,1),(0,0),(0,t)]
 assert -F(1,1000)<t<=0 and edges==[corners[k:k+2]for k in range(6)]
 assert g['periodic']==[False,True]
 B=read('Extra-21')[h]['B']
 H=B['prefix']+[[B['i'],B['received']]]
 assert H[:4]==[[s['ix'],s['y']]for s in read('Ledger-21')['jobs'][h]['B']['steps']]
 N=proof_modes(j,g,a)
 assert N[7][13] in (-1,1) and N[13][7] in (-1,1) and N[7][7]==N[13][13]==0
 K=[N[7],N[13]]
 for v in a['distinct_v']:
  V=axis(j['G'][4],v)
  assert all(sum(w*c[s] for s,w in V.items())==0 for c in K)
 return j,g,H,K
def anchor(body):
 j,g,H,K=base(body['summary']['id']);Q,V=dec(j)
 poles=body['poles'];assert len(poles)==len(Q)==133
 X=[[p+F(x,10**15)for p,x in zip(q,r[1:],strict=True)]for q,r in zip(Q,poles)]
 W=[F(r[0],10**17)for r in poles]
 return j,g,X,W
def sameH(j,g,H,X,W):
 legit(j,X,W)
 for k,r in H:
  q=[F(t,65536)for t in g['addresses'][k]]
  d,_=at_q(j,g,X,W,q)
  assert [round(x)for x in d]==r
def room(j,X,W):
 S=[j['G'][2]*1000*F(a,b)for a,b in [(63,50),(63,50),(5000,3969)]]
 out=[]
 for p,q,w in zip(X,dec(j)[0],W):
  x,y,z=[abs(a-b)*10**6/s for a,b,s in zip(p,q,S)]
  assert max(x,y,z)<F(1,2)and x+y+z<F(3,4)
  out.append(w*S[1]*min(F(1,2)-y,F(3,4)-x-y-z))
 return out
def verify(body):
 info=body['summary'];h=info['id'];M=info['tau_nm'];gamma=F(info['gamma_nm']);n=info['dimension']
 j,g,H,K=base(h);_,_,X,W=anchor(body)
 assert M==j['t']*1000 and H==body['H'] and len(H)==5
 sameH(j,g,H,X,W)
 q=F(info['upper_nm']);assert q<=M-gamma
 tree(j,g,X,W,body['tree'],q)
 D=lcm(*(z.denominator for r in K for z in r))
 k1,k2=[[int(y*D)for y in r]for r in K]
 R=body['L9'];assert len(R)==14 and all(len(b)==n for b in R)
 A=[[k1[c]*a+k2[c]*b for a,b in zip(R[i*2],R[i*2+1])]for i,c in product(range(7),range(19))]
 D*=10**9
 # Y-only motion. Both signs with all combinations inside the open geometric cells.
 er=room(j,X,W)
 ratios=[F(sum(map(abs,b)),D)/s for b,s in zip(A,er)]
 assert max(ratios)<=F(info['peak_capacity_ppm_ceiling'],10**6)<1
 assert len(body['witnesses'])==n
 for t,proof in enumerate(body['witnesses']):
  u,v=map(F,proof['uv']);assert 0<u<1 and 0<v<1
  d,B=at_q(j,g,X,W,(u,v))
  # Rational basis weights B refer to the same physical poles as W.
  N=[b/w for b,w in zip(B,W)]
  scale=lcm(*(t.denominator for t in N));num=[int(x*scale)for x in N]
  row=[dot(num,r)for r in zip(*A)]
  e=F(2*abs(row[t])-sum(map(abs,row)),scale*D)
  assert e>=F(proof['dominance_nm'])>0
  assert abs(d[1]) and (M+gamma)**2-norm2(d)<=2*abs(d[1])*F(proof['necessary_cap_nm'])
  assert d[0]**2+d[2]**2+(abs(d[1])+e)**2>=F(proof['lower_nm'])**2
  assert F(proof['lower_nm'])>=F(info['bad_lower_nm'])>M+gamma
 print('PASS',M,gamma,'nm, lower',n,'control ratio <=',float(max(ratios)), 'leaves',len(body['tree']),flush=True)
if __name__=='__main__':
 cases=get('Cubes-23.json');assert len(cases)==5
 for c in cases:verify(c)
