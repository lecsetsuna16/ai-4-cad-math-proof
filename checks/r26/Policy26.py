"""Online query interface and a second receiver checking only rows of a chosen packet.
Precondition: the physical family and same-source guarantee are authenticated.
No generation of hidden inputs or future receipts in this module.
"""
from Maps26 import *
def probe(T,ask):
 seen={};trace=[];rounds=0
 def batch(keys):
  nonlocal rounds
  if any(q not in seen for q in keys):rounds+=1
  for q in keys:
   if q in seen:continue
   i,j=q
   assert 0<i<T.N and 0<j<T.N
   a=ask(i,j)
   assert len(a)==3 and a[1]==0 and all(type(x)==int and -8<=x<8 for x in a)
   seen[q]=a;trace.append([rounds,i,j,a])
  return [seen[q]for q in keys]
 def one(k,plus=False):return batch([T.index(k,plus)])[0]
 if T.name=='mesh':
  l,r=0,T.M
  while r-l>1:
   k=(l+r)//2
   if one(k)[0]>=1:l=k
   else:r=k
  low,high=batch([T.index(r,-1),T.index(l,1)])
  decision='pass'if low[2]<3 else 'fail'if high[2]>=3 else'review'
 else:
  def step():
   l=0;d=2 if T.gray else 1
   budget=(T.n).bit_length()+d
   while True:
    k=min(T.n,l+(1<<(budget-d-1)))
    y=one(k)
    a,b=y[0]>=3,y[2]>=3;budget-=1
    if not a and not b:return 'pass'
    if a!=b:
     axis=0 if not a else 2
     while k-l>1:
      m=(k+l)//2
      if one(m)[axis]>=3:l=m
      else:k=m
     j=2-axis
     if not T.gray:return 'fail' if one(T.M-k)[j]>=3 else 'pass'
     low,high=batch([T.index(T.M-k),T.index(T.M-l,True)])
     return 'pass' if low[j]<3 else 'fail' if high[j]>=3 else 'review'
    if k==T.n:
     if not T.gray:return 'fail'
     u=one(k,True)
     return 'fail'if max(u[0],u[2])>=3 else 'review'
    l=k
  decision=step()
 return decision,trace

def answer_box(T,bits,rows,compress=False):
 # Outward interval proof independent of search order. Full code parity is
 # only used by the physical oracle. For positive responses the closed
 # cells are conservative even at ties.
 prior=([[Q(16,13),Q(33,13)],[Q(51,13),Q(68,13)]] if T.name=='mesh'
        else [[Q(3),Q(4)]for _ in range(2)])
 bounds=[list(row)for row in prior];use=[[None,None]for _ in range(2)]
 forms={}
 for t,(_,i,j,ans)in enumerate(rows):
  assert 0<i<T.N and 0<j<T.N and len(ans)==3 and ans[1]==0
  U,V=T.uv(i,j,bits)
  assert 0<U<1 and 0<V<1 and (T.name!='mesh' or U<=V)
  if (i,j)in forms:assert forms[i,j]==ans
  forms[i,j]=ans
  for a,r in enumerate(ans[::2]):
   for z,val in enumerate([(r-HALF)/U,(r+HALF)/U]):
    if (val>bounds[a][z] if z==0 else val<bounds[a][z]):
     use[a][z]=t;bounds[a][z]=val
 if any(l>h for l,h in bounds):return 'conflict',[],None
 lo,hi=[sum(y*y for y in ends)for ends in zip(*bounds)]
 L,H=(5-G)**2,(5+G)**2
 if T.policy=='promise':
  label='promise-conflict' if lo>L and hi<H else 'pass'if hi<H else 'fail'if lo>L else 'need-more'
 else:label='pass'if hi<=25 else 'fail'if lo>25 else 'review'if lo>L and hi<H else 'need-more'
 ids=sorted({i for row in use for i in row if i!=None})
 if compress and label in ('pass','fail'):
  side=1 if label=='pass' else 0
  ids=sorted({row[side] for row in use if row[side]!=None})
 return label,[rows[i]for i in ids],(lo,hi)
def verify_packet(item):
 T=design(item['name'])
 return answer_box(T,item['bits'],[[0,i,j,a]for i,j,a in item['packet']])[0]
if __name__=='__main__':
 import sys,json
 for x in json.loads(Path(sys.argv[1]).read_text(encoding='utf8')):
  print(x['name'],len(x['packet']),verify_packet(x))
