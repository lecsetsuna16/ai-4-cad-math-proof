"""Cold continuous decision, joint prior and exact gluing maps. Only inputs are the registered nets."""
from Shell30 import *
def clip(rows,i,h):
 if not rows:return []
 z=[a for a in rows if a[i]<=h]
 for a,b in zip(rows,rows[1:]+rows[:1]):
  if (a[i]-h)*(b[i]-h)<0:
   t=(h-a[i])/(b[i]-a[i]);z.append(tuple((1-t)*r+t*s for r,s in zip(a,b)))
 return hull(z)
def feasible(rows,cuts):
 for i,h in enumerate(cuts):
  if h!=None:rows=clip(rows,i,h)
 return rows
def weights_for(w,V):
 for i,v in enumerate(V):
  if tuple(v)==tuple(w):return [[i,A]]
 for i,j in combinations(range(len(V)),2):
  a,b=V[i],V[j]
  for t in [0,1]:
   if a[t]!=b[t]:
    s=(w[t]-a[t])/(b[t]-a[t])
    if 0<=s<=1 and all(x+s*(y-x)==h for x,y,h in zip(a,b,w)):return [[i,1-s],[j,s]]
 for i,j,k in combinations(range(len(V)),3):
  a,b,c=V[i],V[j],V[k]
  D=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
  den=D(a,b,c)
  if not den:continue
  x=D(a,w,c)/den;y=D(a,b,w)/den
  if min(x,y,1-x-y)>=0:return [[i,1-x-y],[j,x],[k,y]]
 raise ValueError('source not in hull')
def peakK(info):return [peak(info['c']),R],[z[1]for z in info['supports']]
def field(w,M,K):return max(dis(q,k,v)for v,q,k in zip(w,M,K))
def minbox(V,M,K):
 # Exact lower and upper bounds to < 2^-35 um. Feasibility uses a closed threshold.
 lo=O;hi=min(min(K)/2,min(field(w,M,K)for w in V))
 assert feasible(V,[limit(q,k,hi)for q,k in zip(M,K)])
 for _ in range(40):
  t=(lo+hi)/2
  if feasible(V,[limit(q,k,t)for q,k in zip(M,K)]):hi=t
  else:lo=t
 return [lo,hi]
def find_reject(info):
 # Search interior locations on progressively finer physical dyadic grids,
 # using only the public trim and coefficients. The theorem first gives the exact required size.
 m,K=peakK(info);V=info['hull'];cap=[limit(q,k)for q,k in zip(m,K)]
 target=1 if any(min(w[i]for w in V)>cap[i]for i in (0,1))else 2
 for p in range(1,8):
  N=1<<p;best=[None,None]
  for i in [0,1]:
   avail=[]
   for a,b in product(range(1,N),repeat=2):
    x,y=F(a,N)+i,F(b,N)
    if not legal(x,y,info['c'],info['L']):continue
    if (x-info['c'])**2+(y-H)**2==R*R:continue
    if x==F(7,4)and y>=F(3,4)or y==F(3,4)and x>=F(7,4):continue
    u,v,d=info['L']
    if u<=x<=u+2*d and v<=y<=v+2*d:continue
    avail.append((B(x-i,y),x,y))
   if avail:
    q,x,y=max(avail);best[i]=[limit(q,K[i]),x,y]
  for J in combinations([0,1],target):
   if any(best[i]==None for i in J):continue
   C=[best[i][0]if i in J else None for i in [0,1]]
   if not feasible(V,C):return dict(positions=target,p=p,witness=[[i,*best[i]]for i in J])
 return dict(positions=target,dyadic='not found at p<=7')
def decision(info,joint=True):
 M,K=peakK(info);box=[[min(c),max(c)]for c in zip(*info['weights'])]
 V=info['hull']if joint else hull(product(*box))
 cap=[limit(q,k)for q,k in zip(M,K)]
 good=feasible(V,cap);bad=max(V,key=lambda a:field(a,M,K))
 U=field(bad,M,K)
 verdict='reject'if not good else 'pass'if U<=5 else 'both'
 if not joint:return verdict
 rep=dict(label=verdict,threshold=cap,min_range=minbox(V,M,K),maximum=U,high=weights_for(bad,info['weights']))
 if good:rep['pass_vertex']=weights_for(good[0],info['weights'])
 else:rep['proof']=find_reject(info)
 return rep
def solve(o):
 try:
  info=region(o)
  return dict(model=info,decision=decision(info),marginal=decision(info,False))
 except (ValueError,ArithmeticError,AssertionError,KeyError,IndexError,TypeError)as e:
  return dict(open=str(e))
def compare(X,Y):
 if 'open'in X or 'open'in Y:return dict(result='unproved')
 x,y=X['model'],Y['model']
 if x['c']!=y['c']or x['L']!=y['L']:return dict(result='trim differs')
 if x['supports']!=y['supports']:return dict(result='support differs')
 if x['hull']!=y['hull']:
  for a,b in [(x,y),(y,x)]:
   for w in a['hull']:
    try:weights_for(w,b['weights'])
    except ValueError:return dict(result='family differs',side=0 if a is x else 1,missing=w)
  raise AssertionError
 cells=[];area=O
 for i,(l,r,s,t)in enumerate(x['boxes']):
  for j,(a,b,c,d)in enumerate(y['boxes']):
   p,q,h,k=max(a,l),min(b,r),max(c,s),min(d,t)
   if p<=q and h<=k:
    cells.append([i,j,p,q,h,k,int(p<q)+int(h<k)])
    area+=(q-p)*(k-h)
 assert area==2
 return dict(result='equivalent',cells=cells,forward=[weights_for(w,y['weights'])for w in x['weights']],
             back=[weights_for(w,x['weights'])for w in y['weights']])
def main():
 raw=load(sys.argv[1]);sol=list(map(solve,raw));dump(sys.argv[2],sol)
 print('cold',len(sol),Counter(q['decision']['label']if 'decision'in q else 'open'for q in sol))
 print('open reasons',Counter(q['open']for q in sol if 'open'in q))
 if len(sys.argv)>4:
  print(json.dumps(compare(sol[int(sys.argv[3])],sol[int(sys.argv[4])]),default=str))
if __name__=='__main__':main()
