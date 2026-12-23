"""Independent decoder and geometry check, rebuilding a simplicial homeomorphism
from the bit field without reading the generator triangulation."""
from Audit32 import *
def bary(a,y):
 u,v,w=a
 def wedge(s,t,r):return (s[1]-r[1])*(t[0]-r[0])-(s[0]-r[0])*(t[1]-r[1])
 G=wedge(v,u,w)
 assert G>0
 return (wedge(w,v,y)/G,wedge(u,w,y)/G,wedge(v,u,y)/G)
def apply(a,b,x):
 k=bary(a,x)
 return tuple(sum(i*j for i,j in zip(k,z))for z in zip(*b))
def lip(a,b):
 ref=apply(a,b,(Z,Z))
 h=apply(a,b,(O,Z));v=apply(a,b,(Z,O))
 return max(abs(x-z)+abs(y-z)for x,y,z in zip(h,v,ref))
def decode(bits):
 i=0
 def get(n):
  nonlocal i
  i+=n
  return int(bits[i-n:i],2)
 assert get(2)==1
 r=get(1)+1;p=get(2);b=get(4);k=get(4)
 tables={};pt={}
 for _ in range(k):
  X=get(1);Y=get(r-1)if r==2 else 0
  h=1<<p;w=1<<b
  x=X+F(get(p),h);y=F(Y*h+get(p),r*h)
  u=X+F(get(b),w);v=F(get(b),w)
  assert X<u<X+1 and Y<v*r<Y+1
  assert X<x<X+1 and Y<y*r<Y+1
  assert (x,y)not in pt and (u,v)not in pt.values()
  pt[x,y]=u,v
  if (X,Y)not in tables:
   Q=[(X+dx,F(Y+dy,r))for dx,dy in [(0,0),(1,0),(1,1),(0,1)]]
   block=[(Q[j-1],Q[j])for j in range(4)]
   tables[X,Y]=[((a,c,(x,y)),(a,c,(u,v)))for a,c in block]
  else:
   out=[]
   for a,c in tables[X,Y]:
    l=bary(a,(x,y));m=bary(c,(u,v))
    if min(l)<0:
     assert min(m)<0
     out.append((a,c));continue
    assert min(m)>=0 and [v==0 for v in l]==[z==0 for z in m]
    for j in range(3):
     if l[j]:
      j1=(j+1)%3;j2=(j+2)%3
      out.append(((a[j1],a[j2],(x,y)),(c[j1],c[j2],(u,v))))
   assert len(out)==len(tables[X,Y])+2
   tables[X,Y]=out
 assert i==len(bits)
 tri=sum(tables.values(),[]);lips=max(max(lip(a,c),lip(c,a))for a,c in tri)
 for x,y in pt.items():
  assert {apply(a,c,x)for a,c in tri if min(bary(a,x))>=0}=={y}
  assert {apply(c,a,y)for a,c in tri if min(bary(c,y))>=0}=={x}
 return r,p,b,lips,pt,len(tri)
def plan(obj):
 a=decode(obj['head'])
 assert a[3]==F(obj['stretch'])and a[3]<=16 and a[:3]==tuple(obj[k] for k in ['parts','p','b'])
 return a
def checkold():
 d=read('Legacy32.json')
 obj=json.load(open('Repair32.json',encoding='utf8'))
 r,p,b,n,A,g=plan(obj['chart'])
 assert (r,p,b)==(1,2,9)
 T=parse(obj['gates']);L=d['K'];R=d['radius'];eps=F(d['rho'],100000)
 assert {tuple(q) for _,q,k in T.values()}==set(A.values())
 D=dict(radius=R,rho_um=d['rho'],reserve_um=d['reserve'],centers=d['centres'])
 for key,(margin,q,cut)in T.items():
  x,y=q;panel=int(x>1);k=L[panel]
  assert legal(D,x,y) # also clear of y=1/2
  B=[4*u*(1-u)*v*(1-v)for u,v in product([x-panel-eps,x-panel+eps],[y-eps,y+eps])]
  assert min(abs(x-panel-H),abs(y-H))>eps
  v=(H-R*R)**2 if key[0]=='0'else (F(3,8)+R)*(F(5,8)-R)
  def thr(t):return min(3*t/(L[1]-t),t*(1-v)/v/(L[0]-t))
  x0=5-d['gamma'] if key.endswith('lo')else 5
  a,z=thr(x0),thr(x0+d['gamma'])
  def val(q,t):return k*t/(t+1/q-1)
  assert margin==min(cut+H-d['eta']-val(max(B),a),val(min(B),z)-d['eta']-cut-H)>0
 print('PASS repair',float(n),g,len(obj['chart']['head']))
def main():
 ds=read('Dev32.json');ts=read('Tree32.json')
 for i,obj in enumerate(json.load(open('Maps32.json',encoding='utf8'))):
  r,p,b,n,A,g=plan(obj)
  assert r==2 and b==3+i
  def allq(tree):
   if isinstance(tree,str):return set()
   return {tuple(tree['q'])}.union(*(allq(k)for k in tree['children'].values()))
  assert allq(ts[i])==set(A.values())and all(legal(ds[i],*q)for q in A.values())
  print('PASS PL chart',b,p,n,g,len(obj['head']))
 checkold()
if __name__=='__main__':main()
