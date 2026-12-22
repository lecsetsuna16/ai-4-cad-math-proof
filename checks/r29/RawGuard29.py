"""Check the six changed first answers and both corresponding paths on the supplied net.
No import of the chart generator, solver or old plans. Check each source by solving
for physical edge coordinates independently. Use exact rational arithmetic.
"""
from Identity29 import *
def solve(A,y):
 B=[[*row,v]for row,v in zip(A,y,strict=True)]
 n=len(B[0])-1
 for k in range(n):
  j=next(i for i in range(k,len(B))if B[i][k]);B[k],B[j]=B[j],B[k]
  B[k]=[x/B[k][k]for x in B[k]]
  for i in range(len(B)):
   if i!=k:B[i]=[x-B[i][k]*z for x,z in zip(B[i],B[k])]
 assert all(not any(row)for row in B[n:])
 return [row[-1]for row in B[:n]]
def point(P,i,j,reg,second):
 diff=j-i;N=32768;Q=2**34
 w=R(diff,N);s=R(i)+R(P['shift'],P['K'])*diff
 assert abs(diff)<=min(P['K']//2,s,N-s)
 b=next(b for b in P['bands']if b['I']<=s<=b['I']+b['C'])
 z=(s-b['I'])/b['C'];delta=R(P['beta'])*w
 q=[];t=[0,0]
 for (l,r),d,(j,a)in zip(zip(*b['ends']),[-2,3],reg):
  a=R(a);x=R(l)*(1-z)+R(r)*z+R(d,5)*delta
  if second:
   m=R(round(x*Q/(a+(1-a)*x)),Q)
   x=m*a/(1+(a-1)*m)
  u=R(round(x*Q),Q)
  t[j]=u/(a+(1-a)*u)
  q.append(u)
 assert 0<q[0]<1 and 0<q[1]<1 and 4*q[1]>=q[0]
 return tuple(t),tuple(q)
def sample(jobs,t,q,z):
 values=[]
 for (l,r,b,c),forms in jobs:
  if l<=t[0]<=r and b<=t[1]<=c:
   x,y=(t[0]-l)/(r-l),(t[1]-b)/(c-b)
   d,u,v,k,trim,h,*a=[sum(c*x**i*y**j for (i,j),c in p.items())for p in forms]
   assert d and trim/d>=0 and u/d==q[0]*100 and v/d==q[1]*100 and k/d==10*q[0]*q[1]
   values.append((h+dot(a,z))/d)
 assert len(set(values))==1
 return values[0]
def run():
 cases=load('Study29.json');ans=load('Answers29.json');flips=load('Guard29.json')
 tests=asks=0
 for x in flips:
  a=x['flip']
  if not a:continue
  i=x['i'];t=cases[i];c=ans[i]['intrinsic'];plan=c['chart']
  jobs=[(vec(p['rect']),local(p))for p in t['patches']]
  for l,z in enumerate(a['three']):
   src=vec(z)
   y=solve(list(zip(*map(vec,c['edges']))),[v-w for v,w in zip(src,vec(c['center']))])
   assert all(abs(k)<=w for k,w in zip(y,vec(c['width'])))
   for h in range(2):
    X,q=point(plan,*a['first'],c['reg'],h)
    m=sample(jobs,X,q,src)
    assert round(m)==a['first_reply_pairs'][l][h]
    tests+=1
    if not l:
     assert m==R(a['ideal'][h])
     label,path=a[['left','right'][h]]
     e=sum(y)
     assert e==R(a['e'])and (label=='pass'and e<=0 or label=='fail'and e>0 or label=='review'and abs(e)<R(1,10**7))
     for _,i,j,r in path:
      assert [round(sample(jobs,*point(plan,i,j,c['reg'],h),src)),0,0]==r
      asks+=1
  assert len(set(map(tuple,a['first_reply_pairs'])))==3
 print('PASS raw joint boxes and net evaluations:',tests,'first readings;',asks,'paid queries on replay')
if __name__=='__main__':run()
