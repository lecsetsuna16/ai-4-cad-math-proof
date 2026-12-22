"""Reproduce the supplied three-direction test independently, by physical columns.
No calls to N15_three or the R23 optimizer. Rational arithmetic only."""
from Audit22 import *
def inner(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def triangle(m,item):
 h=item['id'];j=U['jobs'][h];g=U['geo'][j['geom']]
 check_geo(j,g,h)
 B=read('Extra-21')[h]['B'];r=item['row']
 assert B['prefix']+[[B['i'],B['received']]]==item['H']
 o=F(1,10**7);M=int(m);T=M+o
 P0,W0=dec(j);X,W=src(j,B,F(r['s']),r['shift_nm']);legit(j,X,W)
 coverage(j,g,X,W,r['good_certificate']);assert F(r['good_certificate']['upper_nm'])<=M-o
 for ix,rep in item['H']:
  assert [round(x)for x in at_q(j,g,X,W,[F(t,65536)for t in g['addresses'][ix]])[0]]==rep
 A=F(r['amplitude_nm'])
 for i,x in enumerate(X):
  for sg in (1,-1):
   y=[x[0]+sg*A/(W[i]*10**6),x[1],x[2]]
   assert xyzcode(j,y)==j['G'][5][i]
   a=[abs(a-b)*10**6/d/M*F(5,6) for a,b,d in zip(y,P0[i],(F(63,50),F(63,50),F(5000,3969)))]
   assert max(a)<F(1,2) and sum(a)<F(3,4)
 K=proof_modes(j,g,item);u,v=map(F,item['uv'])
 a0=axis(j['G'][3],u*65536);U0=[a0[i]for i in range(7)]
 median=next(i for i in range(7)if 2*sum(U0[:i+1])>=1)
 L=[F((k>median)-(k<median))for k in range(7)];L[median]=-inner(U0,L)/U0[median]
 assert inner(U0,L)==0 and max(map(abs,L))<=1
 def kv(i,t):return sum(x*K[i][k]for k,x in axis(j['G'][4],t*65536).items())
 y=[kv(7,v)*b-kv(13,v)*a for a,b in zip(K[7],K[13])]
 y=[z/max(map(abs,y))for z in y];z=K[10]
 for f in [z,y]:
  for w in item['distinct_v']:assert sum(x*f[k]for k,x in axis(j['G'][4],w).items())==0
 assert sum(x*y[k]for k,x in axis(j['G'][4],65536*v).items())==0
 pu,pv=(17,20)if M==5000 else(20,21)
 M0=[];S=[]
 for x,q in [(u,v),(u+F(1,1<<pu),v),(u,v+F(1,1<<pv))]:
  assert 0<x<1 and 0<q<1
  d,D=at_q(j,g,X,W,[x,q]);assert d[0]!=0
  # D contains the rational barycentric weights of the source at this point.
  vec=[sum(D[k]*A*mode(k//19,k%19)/W[k]for k in range(133))for mode in
      (lambda i,k:z[k],lambda i,k:L[i]*z[k],lambda i,k:y[k])]
  M0.append(vec);S.append((T*T-norm2(d))/(2*abs(d[0])))
  assert S[-1]>0
 # M is lower triangular with both entries below (2,1) and (3,1) allowed.
 assert M0[0][1:]==[0,0] and M0[1][2]==M0[2][1]==0
 a,b,c=[M0[i][i]for i in range(3)]
 t=S[0]/abs(a)
 simple=t+(S[1]+abs(M0[1][0])*t)/abs(b)+(S[2]+abs(M0[2][0])*t)/abs(c)
 tight=max(abs(h/a)+abs((k-M0[1][0]*h/a)/b)+abs((l-M0[2][0]*h/a)/c)
           for h,k,l in product(*[(-e,e)for e in S]))
 assert tight<=simple<1
 return dict(tau_nm=M,amplitude=A,upper_nm=r['good_certificate']['upper_nm'],median=median,
  triangle_l1=float(simple),vertex_l1=float(tight),triangle_ceil_12= -((-simple*10**12)//1),denominator=10**12)
if __name__=='__main__':
 T=[triangle(m,item)for m,item in get('Kernel-22.json').items()]
 print(T);(P/'Triad-23.json').write_text(json.dumps(T,indent=1,default=str)+'\n',encoding='utf8')
