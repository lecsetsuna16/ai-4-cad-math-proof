"""Finite certified search. Only the public model and candidate grids are read."""
from fractions import Fraction as F
from itertools import combinations,product
from math import ceil
from pathlib import Path
from functools import lru_cache
from collections import Counter
import csv,json
D=Path(__file__).resolve().parent
pub=json.loads((D/'Public-27.json').read_text())
G=F(pub['margin']);B=pub['physical_bits']
BOX=[tuple(map(F,p))for p in pub['box']]
T=pub['target']
Y=max(map(abs,BOX[1]));Z=sum(BOX[2])/2;DZ=BOX[2][1]-Z
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def row(u,v):
 terms=[u**i*v**j for i,j in pub['terms']]
 return tuple(dot(terms,t)for t in zip(*pub['weights']))
def det(a,b,c):
 return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
def curves():
 for c in map(F,pub['curve_coefficients']):
  # Rank of the degree <= 4 pullback, by unisolvent evaluation.
  pts=[F(i,4)for i in range(5)]
  R=[row(u,u+c*u*(1-u))for u in pts]
  rank3=any(det(*m)for m in combinations(R,3))
  # This version compiles affine diagonal and quadratic shear in v only.
  # The two driver coefficients must agree everywhere, and the middle one has
  # the prescribed quadratic shape. Five nodes suffice by the degree bound.
  good=all(a==q and b==2*q*q and d==q for q,(a,b,d)in zip(pts,R))
  assert good or rank3
  yield [str(c),2 if good else 3,c>=-F(3,4),good]
def A(u):return 2*u*(1-u)
def gain(u):return 1/(2*(1-u))
@lru_cache(None)
def band(N,b,K,C,t,wcode):
 # C columns of usable search, with K integer row offsets each.
 center=t/T;R=(K-1)//2;alpha=T/(Z*K)
 length=F(ceil(A(center)*Y*F(wcode,100)/T*10**8),10**8)
 delta=2*length/(C-1)
 l=center-length;r=center+length
 amin=min(A(l),A(r));amax=A(center)+2*length
 q=F(1,2**b)
 dy=R*alpha*delta
 assert (l-dy-q>r/4 and r+dy+q<1)
 if delta<=q or alpha*delta<=q:return None
 maxm=(T*length+Z*dy)/amin
 if T/K<=2*maxm:return None
 # Wholly nominal signs, with a conservative bound for both roundings.
 E=((DZ+Y*r)*dy+F(262,100)*q)/amin
 W=delta*(F(T,K)+2*maxm)/amin
 edge=T*length/amax
 return dict(t=t,C=C,l=l,r=r,delta=delta,slope=N*delta,pad=R,amin=amin,err=E,gap=W,
             cap=edge,first=gain(l),last=gain(r),width=length,slots=K*C)
def check_input():
 assert pub['trim']=='V>=U/4' and row(1,1)==(1,2,1) and row(0,0)==(0,0,0)
 assert pub['terms']==[[1,0],[2,0],[1,1],[0,1]]
 assert BOX[1][0]==-BOX[1][1] and T==5 and Z==2
 for u,v in product([0,1],repeat=2):
  for x,y,z in product(*BOX):
   assert 0<x+(2*u+v)*y<=F(313,100)and 0<z+u*y<=F(211,100)
 assert sum(c[-1] for c in curves())==1
def lower_bits(): # light, independently checkable counting constant
 step=F(456,100)*G
 assert (F(505,100)-F(1,2))*G*F(1001,1000)<step
 return (3*int(2*(Y-100*G)/step)-1).bit_length()
def search(p,b=B):
 N=1<<p;stats=Counter()
 ok=[]
 for g,part,K,w in product(pub['guard_denoms'],[0,2,3,4,5,6],pub['K'],pub['width_codes']):
  m=N//g;room=N-3*m
  C1=room*part//8-K+1 if part else (2**(lower_bits()-2)-1)//K
  left=C1+K-1;C2=room-left-K+1
  if min(C1,C2)<80:continue
  table=[band(N,b,K,C1 if k==0 else C2,t,w) for k in range(2)for t in [F(i,2)for i in range(1,2*T,2)]]
  for i,j in combinations(range(T),2):
   a,h=table[i],table[T+j];stats['total']+=1
   if not a or not h:stats['order']+=1;continue
   if a['cap']<Y:stats['first_window']+=1;continue
   step=a['err']+h['err']+G/1000
   if h['cap']<=Y+step:stats['second_window']+=1;continue
   gap=h['first']-a['last']
   if gap<=0:stats['gain']+=1;continue
   radius=(a['gap']+h['gap']+step+a['err']+h['err'])/gap
   if radius>=G:stats['precision']+=1;continue
   alpha=F(T,Z*K)
   i1=m+a['pad'];i2=m+left+m+h['pad']
   knots=[(0,F(0)),(i1-a['pad'],a['l']-a['pad']*a['delta']),
     (i1+C1-1+a['pad'],a['r']+a['pad']*a['delta']),
     (i2-h['pad'],h['l']-h['pad']*h['delta']),
     (i2+C2-1+h['pad'],h['r']+h['pad']*h['delta']),(N,F(1))]
   assert knots[1][0]==m and knots[-2][0]<=N-m
   slopes=[(y-x)*N/(k-j)for (j,x),(k,y)in zip(knots,knots[1:])]
   assert min(slopes)>0 and 0<alpha<=1
   L=max(max(slopes),F(g)+(1-alpha)*max(slopes));I=(2-alpha)/(alpha*min(slopes))
   bill=(a['slots']+1-1).bit_length()+2
   obj=dict(p=p,b=b,K=K,w=w,g=g,part=part,alpha=alpha,knots=knots,first_column=[i1,i2],bands=[a,h],
            threshold_gap=gap,guard=step,bound=radius,forward=L,inverse=I,budget=bill)
   ok.append(obj)
 stats['guaranteed']=len(ok)
 assert stats['total']==sum(v for k,v in stats.items()if k!='total')
 return stats,ok
def select(items,limit):
 valid=[q for q in items if max(q['forward'],q['inverse'])<=limit]
 key=lambda q:(q['budget'],q['inverse'],q['bound'],q['g'],q['K'],q['part'],q['w'])
 return min(valid,key=key)if valid else None
def write(n,s):(D/n).write_text(json.dumps(s,indent=1,default=str)+'\n',encoding='utf8')
def main():
 check_input()
 out={};counts=[]
 for p in pub['p']:
  stats,choices=search(p)
  for limit in pub['budgets']:
   opt=select(choices,limit)
   rem=sum(max(q['forward'],q['inverse'])<=limit for q in choices)
   counts.append(dict(p=p,limit=limit,**{k:stats[k]for k in ['total','order','first_window','second_window','gain','precision','guaranteed']},within=rem))
   print(p,limit,rem,'of',stats['total'],None if not opt else [opt['budget'],opt['K'],opt['g'],opt['part'],opt['w'],[str(x['t'])for x in opt['bands']],float(opt['bound']),float(opt['inverse'])],flush=True)
   if opt:out[f'{p}-{limit}']=opt
  band.cache_clear()
 write('Plans-27.json',dict(curves=list(curves()),plans=out))
 with (D/'Search-27.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.DictWriter(f,list(counts[0]));w.writeheader();w.writerows(counts)
if __name__=='__main__':main()
