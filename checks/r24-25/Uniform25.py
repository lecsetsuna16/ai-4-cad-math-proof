"""N15: all-history refinement of the previous upper bound. No source coordinates."""
from Bound24 import lebesgue, vertical
from Grid24 import *
SETS=[
[2,114,402,862,1488,2275,3213,4294,5504,6831,8261,9778,11366,13009,14687,16384,18081,19759,21402,22990,24507,25937,27264,28474,29555,30493,31280,31906,32366,32654,32766],
[37,231,592,1114,1793,2622,3592,4694,5915,7244,8666,10168,11733,13347,14991,16650,18306,19942,21542,23088,24566,25960,27256,28440,29501,30427,31209,31838,32309,32617,32758]]
def pools(side):
 return [[F(N-x if side else x,N)for x in s]for s in SETS]
def bern_bound(c):
 out=[]
 for side in range(2):
  A,B=pools(side);assert len(set(A+B))==62 and set(A+B).isdisjoint(c.Y)
  assert all(c.bounds[side]<x<c.bounds[side+1]for x in A+B)
  lam=max(sum(map(abs,lag(nodes,t)))for t in c.Y if (t>=half)==side for nodes in(A,B))
  assert lam<F(16,5)
  d=1<<90
  R={v:[int(y*d//1)for y in c.k(v)]for v in A+B}
  def bound(a,b,u,v):
   gain=abs(a)+abs(b)+abs(u)+abs(v)
   num=abs(a*v-b*u)-gain-2;assert num>0
   return F((gain+4)*d,num)
  upper=max(bound(*R[x],*R[y])for x in A for y in B)
  out.append((str(lam),ceil(upper)))
 return out
def limits(c,chartbounds):
 m=c.m;D=m*min(c.D);M=c.M
 T=(F(289)+F(51,20)*12*(1-D)/D)/D
 lip=ceil(T*(M+3)*F(100,99))
 spread=300*m*m*F(5,16)-3
 assert spread>=58
 # In the pair pool the 7 levels have j-step distance >= j*(R-4)/6 - 1.
 # Each location is moved by at most 2^-50 from its genuine crossing.
 q=T*(half+F(3,2)/spread)*F(100,99)
 sep=lambda j:(F(j,6)*(1-4/spread)-1/spread)/q-F(2,1<<50)
 assert sep(1)>0
 invU=sum(1/prod(sep(abs(i-j))for j in range(7)if i!=j)for i in range(7))
 row=max(x[1]for x in chartbounds)
 H=invU*row/m
 V=max(z['inverse_bound']for z in vertical(c))*F(4)/m
 assert 2*H*F(1,10**50)+2*row*F(1,10**35)/m<F(1,10**16)
 return dict(M=M,Dmin=D,T=T,lip=lip,spread=spread,relative=q,sep=str(sep(1)),U_norm=ceil(invU),V_norm=row,U_upper=ceil(H),V_upper=ceil(V))
def price(B,margin,policy):
 w=margin*(2 if policy=='promise'else 1)
 gain=max(B['lip']*B['U_upper'],L*B['V_upper'])
 p=50
 # Reserve 1e-13 nm per axis for numerical outward rounding
 while 3*(F(gain,2**p)+F(1,10**13))**2>=w*w:p+=1
 k=14+42*p
 return dict(tau_nm=B['M'],margin_nm=margin,contract=policy,depth=p,points=k,rounds=p+1,address_bits=k*2*p,response_bits=k*84,
  worst_component_diameter_nm=float(F(gain,2**p)),old_depth={(5000,False,False):151,(5000,False,True):152,(5000,True,False):172,(5000,True,True):173,
   (50000,False,False):151,(50000,False,True):152,(50000,True,False):173,(50000,True,True):174}[B['M'],margin<F(1,4),policy=='review'])
def main():
 k,h=lebesgue([F(x,N) for x in G12],12)
 assert k< F(51,20) and h<289
 out={};rows=[]
 for M in (5000,50000):
  c=Frame(M).norm();bc=bern_bound(c)
  B=limits(c,bc);out[M]=dict(limits=B,checks=bc)
  print(M,[float(F(a))for a,b in bc],B['V_norm'],B['lip'],float(F(B['sep'])),B['U_norm'])
  for g,policy in product([F(1,4),F(1,10**7)],['promise','review']):
   a=price(B,g,policy);rows.append(a);print(g,policy,a['depth'],a['points'])
 write('Constants-25.json',out);table('Uniform-25.csv',rows)
if __name__=='__main__':main()
