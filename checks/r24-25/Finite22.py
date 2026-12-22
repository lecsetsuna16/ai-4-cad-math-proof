"""Finite precision upper bounds, no claim of optimality outside specified menus."""
from Cases22 import *
def inverse(A):
 n=len(A)
 G=[r+[F(i==k) for k in range(n)] for i,r in enumerate(A)]
 for i in range(n):
  k=next(k for k in range(i,n)if G[k][i])
  G[i],G[k]=G[k],G[i];G[i]=[x/G[i][i]for x in G[i]]
  for j in range(n):
   if j!=i and G[j][i]:
    G[j]=[x-G[j][i]*y for x,y in zip(G[j],G[i])]
 B=[v[n:]for v in G]
 assert all(mvec(x,y)==int(i==j)for i,x in enumerate(A)for j,y in enumerate(zip(*B)))
 return B
def bestdepth(C):
 j=C.j;_,rs,V=kernels(C);other=[i for i in range(19)if i not in rs]
 # 7 x 17 legal addresses. Include all five previously known addresses.
 x=sorted(set(C.menu[i][0] for i,_ in C.H))
 while len(x)<7:
  k=max((v for v in C.X if v not in x),key=lambda u:min(abs(v-u)for v in x))
  x.append(k)
 x.sort()
 B=rows(j['G'][4],C.Y)
 X=inverse(rows(j['G'][3],x))
 Y=inverse([[r[i]for i in other]for r in B])
 L=max(sum(map(abs,r))for r in X)*max(sum(map(abs,r))for r in Y)
 w=min(F(l,j['wscale'])for l,_,_ in j['w'])
 dw=max(F(r-l,j['wscale'])for l,_,r in j['w'])
 side=[s*C.M*F(6,5)for s in [F(63,50),F(63,50),F(5000,3969)]]
 D=F(10**6,j['unit'])*sum(max(v)-min(v)for v in zip(*j['X']))+sum(side)
 W0=D*dw/w
 sq=norm2(side)
 sqrt3=F(1732051,10**6);S=F(isqrt(int(sq))+1);assert S*S>=sq and sqrt3**2>3
 out=[]
 for gamma,policy in product([F(1,4),F(1,10**7)],['promise','review']):
  width=gamma*(2 if policy=='promise'else 1)
  for plan in ['all-slots','new-114+slots','given-W-grid119','given-W-ideal289']:
   if plan=='all-slots':a,b,c=F(0),S,W0
   else:
    a=L*sqrt3/w if plan!='given-W-ideal289'else F(0)
    b=2*S/w
    c=W0*(1+L/w) if plan=='new-114+slots'else F(0)
   # Integer displayed prices only. q=0 represents 1 nm; k=0 means no refinement.
   candidates=[]
   for kq in range(121 if a else 1):
    if a/(1<<kq)>=width:continue
    for kw in range(121 if c else 1):
     remain=width-a/(1<<kq)-c/(1<<kw)
     if remain<=0:continue
     kp=max(0,(b.numerator*remain.denominator//(b.denominator*remain.numerator)).bit_length())
     cap=a/(1<<kq)+b/(1<<kp)+c/(1<<kw)
     assert cap<width
     charge=(119*3*kq if a else 0)+(399 if plan=='all-slots'else 42)*kp+133*kw
     candidates.append((charge,kq,kp,kw,cap))
   charge,kq,kp,kw,cap=min(candidates)
   out.append(dict(tau_nm=C.M,margin_nm=gamma,policy=policy,plan=plan,new_vector_queries=114 if a else 0,
     depth_response=kq,depth_XYZ=kp,depth_W=kw,extra_prefix_bits=charge,
     diameter_upper_nm=float(cap),available_limit_nm=width))
 return dict(old_ids=sorted(C.Hs),u=x,v=C.Y,pivots=rs,interpolation_norm=L,weight_min=w,weight_width=dw,side_nm=side,diameter_nm=D),out
if __name__=='__main__':
 data={};out=[]
 for m in META:
  C=Case(m);data[C.M],details=bestdepth(C);out.extend(details)
  print('u =',data[C.M]['u'],'interpolation norm',float(data[C.M]['interpolation_norm']))
 save('Interpolation-22.json',data);csvout('Finite-22.csv',out)
