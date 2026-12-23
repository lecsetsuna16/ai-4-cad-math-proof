"""Two triangular, boundary-fixed shears. No third-party geometry libraries."""
from Audit33 import *
P=2;N=1<<P;O=F(1);Z=F(0)
def blocks(X,Y,FN):
 data=[]
 for a,b in zip(X,X[1:]):
  for c,d in zip(Y,Y[1:]):
   l,r,t,u=(a,c),(b,c),(b,d),(a,d)
   for q in [(l,r,t),(t,u,l)]:
    data.append([q,[FN(*v)for v in q]])
 return data
def stretch(Q):
 def h(p,q):
  a,b,c=p
  def diff(v,w):return v[0]-w[0],v[1]-w[1]
  x,y=diff(b,a);s,t=diff(c,a);l=x*t-y*s
  assert l>0
  return max((abs(t*j-y*k)+abs(x*k-s*j))/l for j,k in zip(diff(q[1],q[0]),diff(q[2],q[0])))
 return max(h(p,q)for p,q in Q),max(h(q,p)for p,q in Q)
def make(land):
 X=sorted({Z,O}|{p[0]for p,t in land});Y=sorted({Z,O}|{p[1]for p,t in land})
 L={Z:Z,O:O}
 for p,q in land:
  if p[0]in L:assert L[p[0]]==q[0]
  L[p[0]]=q[0]
 assert [L[x]for x in X]==sorted(set(L.values()))
 W=blocks(X,Y,lambda x,y:(L[x]if 0<y<1 else x,y))
 D=sorted(L.values())
 def f(x,y):
  V=sorted([(Z,Z),(O,O)]+[(p[1],t[1])for p,t in land if t[0]==x])
  for (a,b),(c,d)in zip(V,V[1:]):
   if a<=y<=c:return x,b+(d-b)*(y-a)/(c-a)
  raise ValueError('no slot')
 V=blocks(D,Y,f)
 a,b=stretch(W);c,d=stretch(V)
 return dict(land=land,stages=[W,V],upper=[a*c,b*d],per_stage=[a,b,c,d])
def word(n,b):
 assert int(n)==n and 0<=n<2**b
 return format(int(n),'0%db'%b)
def generate(Q):
 xs=sorted({x for x,y in Q});assert len(xs)==3
 pts=sorted(Q);best=None
 for vals in product(*[list(combinations(range(1,4),sum(t[0]==x for t in pts)))for x in xs]):
  X=dict(zip(xs,[F(i,4)for i in (1,2,3)]))
  L=[((X[x],F(r,4)),(x,y))for (x,y),r in zip(pts,sum(vals,()))]
  A=make(L)
  if best==None or max(A['upper'])<max(best['upper']):best=A
 code=word(len(pts),3)
 for p,q in best['land']:
  code+=''.join(word(i*4,2)for i in p)+''.join(word(i*16,4)for i in q)
 assert max(best['upper'])<=16
 return dict(best,header=code)
def main():
 q=read('Policy33.json')
 L=[generate(read('Choice33.json')[0][-1]['plan'][:3]),generate(q['outer']+q['middle'])]
 write('Charts33.json',L)
 for a in L:print(a['land'],a['upper'],len(a['header']))
if __name__=='__main__':main()
