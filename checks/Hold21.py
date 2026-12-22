"""New manufactured surface after freeze. Same BCC and weight cells.
Only U,G,V are purchasable from the tiny test interface."""
from fractions import Fraction as F
from math import comb,isqrt,lcm
from itertools import combinations,product
from functools import lru_cache
from pathlib import Path
import json
P=Path(__file__).parent
A={'L0':(0,0,1),'L1':(1,0,1),'R0':(0,1,0),'R1':(0,1,1)}
def make():
 U=['0','1/4','3/4','1']
 knot=['0']*3+['1/4']*2+['3/4']*2+['1']*3
 poles=[[5*i,10*j,2380*int(j==1)]for i,j in product(range(7),range(3))]
 a,b=F(63,50)*F(6,1000),F(5000,3969)*F(6,1000)
 D=lcm(a.denominator,b.denominator*2)
 points=[[int(x*a*D),int(y*a*D),int(z*b*D/2)]for x,y,z in poles]
 G=['B',5,6,[2,7,0,knot],[2,3,0,['0']*3+['1']*3],poles]
 w=['W',4,[[0,0]for _ in poles]]
 j=dict(X=points,t=5,b=4,D=0,wscale=64,w=[[63,64,64]for _ in poles],unit=D,G=G,W=w)
 charts=[[[l,r,'0','1'],[[[[3*(i+2*s)+j,comb(2,i)*comb(2,j)]]for j in range(3)]for i in range(3)]]for s,(l,r)in enumerate(zip(U,U[1:]))]
 outside=[[0,0,1],[1,0,1],[1,1,1],[0,1,1],[0,0,1]]
 ring=[]
 for i in range(4):
  C=[]
  for x,y,w0 in [(1,0,1),(1,1,1),(0,2,2)]:
   for _ in range(i):x,y=y,-x
   C.append([6*w0+x,4*w0-y,16*w0])
  ring.append(C)
 a=[[0,32768],[16384,32768],[65536,32768]]
 g=dict(addresses=a,charts=charts,periodic=[False,False],
   T=['T','0',['0','1','0','1'],[],[[[x,y]for x,y in zip(outside,outside[1:])],ring]])
 return j,g
def contacts(c):return (int(c[0]),int(c[1]),int(c[2]))
def response(j,abc,i,t):
 u,g,v=abc
 l=F(1,1<<20)
 x=l+t*(u if i==0 else g if 2<=i<=4 else 0)
 y=l+t*(u if i==0 else v if 4<=i<=6 else 0)
 z=F(j['X'][1][2],j['unit']);w=F(j['X'][2][1],2*j['unit'])
 D=4-x-y
 return [0,round(10**6*w*(x-y)/D),round(10**6*z*(x+y)/(2*D))]
def receipt(j,g,c,addr,t):
 from Check21 import axis
 i,j0=addr;u,d=axis(j['G'][3],i),axis(j['G'][4],j0)
 a,b,e=A[c];k=F(1,1<<20)
 r={3*h+l:f*q for h,f in u.items()for l,q in d.items()}
 def move(h,l):
  if l==1:return F(1)
  return 1-k-t*(a if h==0 else int((2<=h<=4)and b)if l==0 else int(h>=4 and e))
 w={k:z*move(*divmod(k,3))for k,z in r.items()}
 total=sum(w.values())
 return [round(sum((w[h]/total-r[h])*j['X'][h][i]for h in w)*10**6/j['unit'])for i in range(3)]
def dp(H):
 ids=tuple(A);J=range(3)
 def pure(ids):return len({x[1]for x in ids})<=1
 def groups(ids,i):
  return [tuple(x for x in ids if H[x][i]==z)for z in {H[x][i]for x in ids}]
 def fixed(S):
  return all(any(H[x][i]!=H[y][i]for i in S)for x in A for y in A if x[1]!=y[1])
 @lru_cache(None)
 def cost(ids,menu):
  if pure(ids):return 0
  return min([1+max(cost(t,tuple(k for k in menu if k!=i))for t in groups(ids,i))for i in menu]+[99])
 fixedok=[len(c)for n in range(4)for c in combinations(J,n)if fixed(c)]
 a=cost(ids,tuple(J))
 assert min(fixedok)==3 and a==2
 return [min(fixedok),a]
def main():
 from Check21 import over
 j,g=make()
 eps=F(1,1<<20);lo=F(1,414);hi=F(1,408)
 assert 1-hi-eps>F(63,64)
 X,Y,Z=[F(max(u[a]for u in j['X']),j['unit'])for a in range(3)]
 z=Z*(hi*F(27,128)+eps/4)/(1-hi-eps)
 ub=z*z+(X*X+Y*Y)*((hi+eps)/(1-hi-eps))**2
 lb=Z*(lo+eps)/4
 assert ub<F(5,1000)**2 and lb>F(5,1000)
 # Inactive vs active observations at the three designated stations
 assert Z*eps/(4-2*eps)<F(1,10**5)and Z*lo/8>F(1,1000)
 print('safe <= nm',isqrt(int(ub*10**12))+1,'bad >= nm',int(lb*10**6))
 H={};runs={}
 for t in [lo,F(1,410),hi]:
  for c,v in A.items():
   H[c]=[tuple(receipt(j,g,c,a,t))for a in g['addresses']]
   assert H[c]==[tuple(response(j,v,i,t))for i in [0,2,6]]
   assert [int(r[2]>500)for r in H[c]]==list(v)
   site=receipt(j,g,c,[0 if c[0]=='L' else 49152,32768],t)
   assert over(site,j['t'])==(c[1]=='1')
  print(t,dp(H),H if t==F(1,410)else '')
  if t==F(1,410):runs=H.copy()
 from Policy21 import act,phi
 m=phi(g,21);trace={}
 for plan in 'BQPRF':
  trace[plan]={};bank={}
  for c in A:
   hist=[];available=list(A)
   while len({i[1]for i in available})>1:
    i,rule,d=act(j,g,m,hist,plan,bank)
    hist.append((i,list(runs[c][i])))
    available=[k for k in available if runs[k][i]==runs[c][i]]
   trace[plan][c]=[i for i,y in hist]
  print(plan,trace[plan])
 (P/'Hold-21.json').write_text(json.dumps(dict(j=j,g=g,designs=A,reports=runs,paths=trace),separators=(',',':'))+'\n')
if __name__=='__main__':main()
