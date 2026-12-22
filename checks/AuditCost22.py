"""Check prefix thresholds and prove absence of a cheaper cover independently.
Uses Audit22's collocation matrices, no call to Cost22, Kernel22 or Line22."""
from Audit22 import get,P,src,U,read,proof_modes,dec,F,isqrt
import csv,heapq,ast
from itertools import combinations
def table(name):
 with (P/(name+'-22.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def first(x,y):
 if x==y:return None
 assert 0<x<1 and 0<y<1
 # A common long prefix lets us locate the first differing digit by XOR.
 d=32
 while True:
  v=(int(x*(1<<d))^int(y*(1<<d)))
  if v:return d-v.bit_length()+1
  d*=2
def audit(A,res,mul=1,add=0):
 cost=res['price'];plan=res['actions']
 assert sum(mul*k+add for j,k in plan)==cost and len(set(j for j,k in plan))==len(plan)
 assert all(any(t[j] and t[j]<=k for j,k in plan)for t in A)
 children=[set() for _ in A]
 for col in zip(*A):
  for k in set(col)-{None}:
   mask=sum(1<<i for i,d in enumerate(col)if d and d<=k)
   for i,d in enumerate(col):
    if d and d<=k:children[i].add((mul*k+add,mask))
 # Uniform cost search. Only paths with total less than the claimed optimum matter.
 root=(1<<len(A))-1
 queue=[(0,root)];dist={root:0}
 while queue:
  d,s=heapq.heappop(queue)
  if d!=dist[s]:continue
  assert s
  for w,mask in children[s.bit_length()-1]:
   z=s&~mask
   if d+w<dist.get(z,cost):
    assert z, 'cheaper solution exists'
    dist[z]=d+w;heapq.heappush(queue,(d+w,z))
 return cost
def bank():
 raw=get('Kernel-22.json');opt=get('SlotCosts-22.json');V=read('Extra-21')
 scale=[F(63,50),F(63,50),F(5000,3969)]
 count=solves=0;extra=[]
 for row in table('BitRange'):
  m=row['tau_nm'];name=row['family'];item=raw[m];t=item[name];h=item['id']
  j=U['jobs'][h];g=U['geo'][j['geom']];x,w=src(j,V[h]['B'],F(t['s']),t['shift_nm'])
  Q,_=dec(j);K=proof_modes(j,g,item)
  prices=opt[m+'-'+name]['rows'];sc=vc=vh=0;least=[]
  for i in range(7):
   R=[];r=prices[str(i)]
   for a in range(3):
    T=[]
    for y in t['alternatives']:
     if y['row']!=i or y['axis']!=a:continue
     cells=[]
     for l,c in enumerate(K[y['omitted']]):
      b=19*i+l
      L=scale[a]*j['G'][2]*1000
      base=(x[b][a]-Q[b][a])*10**6/L+F(1,2)
      cells.append(first(base,base+F(y['step_nm'])*c/(w[b]*L)))
      count+=1
     T.append(cells)
    assert len(T)==19 and T==r['scalar'][a]['matrix']
    sc+=audit(T,r['scalar'][a]['opt']);R.extend(T)
   vc+=3*audit(R,r['vector'])
   vh+=audit(R,r['vector_header'],3,8);solves+=5
   choices=[]
   for col,k in combinations(range(19),2):
    for u in set(t[col]for t in R if t[col]):
     rest=[t[k] for t in R if not t[col] or t[col]>u]
     if rest and None not in rest:choices.append((3*(u+max(rest)),col,u,k,max(rest)))
   least.append(min(choices))
  assert [sc,vc,vh]==[int(row[z])for z in ('scalar_bits_min','vector_payload_min','vector_plus_8_per_pole_min')]
  fixed=sum(x[0]for x in least)
  print('PASS',name,m,sc,vc,vh,'exactly 14',fixed,flush=True)
  extra.append([name,m,vc,fixed,least])
 with (P/'Fewest-22.csv').open('w',encoding='utf-8-sig',newline='')as f:
  wr=csv.writer(f);wr.writerow(['bank','tau_nm','unrestricted_bits','exactly14_bits','per_row_cost_j_depth_j_depth'])
  wr.writerows(extra)
 print('PASS',count,'entry thresholds,',solves,'optima')
def check_line():
 M=get('Line-22.json')['model'];p=F(3,8);Y=F(756000);h=F(1190*6000*5000,3969)
 n=10**80
 a=isqrt(int((p*p*((Y/2)**2+((1-p)*h)**2))*n*n))
 def bounds(x):
  return [x/(F(b,n)+F(5,8)*x)for b in [a,a+1]]
 def out(i,k,s):
  if i==4:return (min((1<<k)-1,((1<<k)*(1-64*s))//1),)
  v=F(M['menu'][i][1],65536);t=2*v*(1-v)
  errs=[0,(1-2*v)*Y*t*s/(1-(1-t)*s),(1-t)*h*t*s/(1-(1-t)*s)]
  return tuple((round(y),min((1<<k)-1,((1<<k)*(y-round(y)+F(1,2)))//1))for y in errs)
 def level(x,i,k):
  a,b=[out(i,k,z)for z in bounds(x)]
  assert a==b
  return a
 def price(i,k):return (5+k if i==4 else (0 if i==0 else 9)+3*k)
 T=table('LineCosts')
 for r in T:
  g=F(r['gamma_nm']);promise=r['policy']=='promise';policy=r['interface']
  L=[F(5000)-g,F(5000),F(5000)+g]
  moves={0:0};complete=1 if promise else 3
  for i in range(5):
   choices={0:0}
   for k in range(int(i==4),80):
    if i+k and not dict(original=i==0,new_only=1<=i<=3 and k==0,mixed=i<4,weight_only=i==4,all=True)[policy]:continue
    x,y,z=[level(b,i,k)for b in L]
    code=int(x!=z)if promise else int(x!=y)+2*int(y!=z)
    choices.setdefault(code,price(i,k))
    if code==complete:break
   updated={}
   for u,d in moves.items():
    for v,e in choices.items():updated[u|v]=min(d+e,updated.get(u|v,10**6))
   moves=updated
  value=int(r['fixed_price'])if r['fixed_price']else None
  assert value==moves.get(complete) and r['adaptive_price']==r['fixed_price']
  if value is not None:
   acts=ast.literal_eval(r['asks'])
   assert sum(price(i,k)for i,k in acts)==value
   sig=[tuple(level(b,i,k)for i,k in acts+[(0,0)])for b in L]
   assert sig[0]!=sig[2] and (promise or len(set(sig))==3)
 print('PASS',len(T),'line prices')
if __name__=='__main__':check_line();bank()
