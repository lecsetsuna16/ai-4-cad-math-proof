"""Public inputs only. No evaluation-side data; depth-limited fixed pair comparison."""
from Map32 import *
def one(d,b,p):
 if not p:return dict(status='no_pair')
 x,y=p
 A=[mats(d,z)for z in p]
 if not tests(*A):
  M=tests(*A,True)
  i=next(k for k,w in enumerate(M)if w[2])
  c=M[i][2][0];witness=[]
  for j in range(2):
   a,h=intersect(A[0][i*2+j][c[0]],A[1][i*2+j][c[1]])
   witness.append([levels(d)[i*2+j][0],(a[0]+h[0])/2])
  return dict(status='collision',pair=p,answer=c,witness=witness)
 return dict(status='ok',pair=p,pm=margin(d,x,y))
def exercise(d):
 assert d['contract']=='hard'
 r=solve(d)
 b=d['b']
 L,R=legal(d,b)
 assert L and R
 result=dict(opt=r)
 # all methods see the same safe mask. First legal nearest to an original quadrant centre.
 def score(q,method):
  x,y=q;side=int(x>1);v=coeff(d,x,y)
  if method=='uniform':return (x-H-side)**2+(y-H/2)**2
  if method=='gain':return -v[1]
  if method=='peak':return -(v[0]+d['limit']*v[1]+abs(v[2]))
  if method=='scalar':
   # Ignore nuisance at design time and maximize nominal distance across a bin break
   a,h=[val(v,u,0)for u in (-d['gamma'],d['gamma'])]
   return -max(min(i+H-a,h-i-H)for i in range(-4,6))
 for method in ('uniform','gain','peak','scalar'):
  p=[min(row,key=lambda q:(score(q,method),q))for row in (L,R)]
  result[method]=one(d,b,p)
 if r.get('xy'):
  result['chart']=compilemap(r['xy'],2,r['b'],d['maxstretch'])
  assert one(d,r['b'],r['xy'])['pm']==r['eta_pm']
 return result
def run():
 out=[]
 for d in read(sys.argv[1]):
  if d['contract']!='hard':continue
  r=exercise(d);out.append(r)
  print(r['opt'].get('b'),r['opt'].get('eta_pm'),[(k,v['status'])for k,v in r.items()if k not in ['opt','chart']],flush=True)
 write(sys.argv[2],out)
if __name__=='__main__':run()
