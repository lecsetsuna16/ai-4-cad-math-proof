"""Curve extraction, tensor coefficients and exact NURBS examples. No drawing approximation."""
from Discover33 import *
def bern(n,x):return [math.comb(n,k)*x**k*(1-x)**(n-k)for k in range(n+1)]
def invert(W):
 n=len(W)
 R=[row+[O if i==j else Z for j in range(n)] for i,row in enumerate(W)]
 for i in range(n):
  k=next(k for k in range(i,n)if R[k][i])
  R[k],R[i]=R[i],R[k]
  R[i]=[v/R[i][i]for v in R[i]]
  for k in range(n):
   if k!=i:R[k]=[x-R[k][i]*v for x,v in zip(R[k],R[i])]
 return [r[n:]for r in R]
def alternative(d,x):
 # A negative control with a different source prior and quantizer; same register and trims.
 for j,(c,h,*_) in enumerate(sorted(d['pieces'])):
  if abs(x-c)<=h:
   a=(1-((x-c)/h)**2)**2
   T=([0,1,1,0,0,0],[0,1,0,1,0,0],[0,0,1,1,0,2])[j]
   return [(1-a)*v+a*w for v,w in zip([5,1,0,0,0,0],T)]
 return [5,1,0,0,0,0]
def build(d,negative=False):
 Y=[F(j,3)for j in range(4)];U=[F(i,4)for i in range(5)]
 grid=sorted([0,d['crest'],1]+[c+s*h for c,h,*_ in d['pieces'] for s in (-1,1)])
 W=invert([[i*j for i,j in product(bern(4,u),bern(3,v))]for u,v in product(U,Y)])
 poles=[]
 for l,h in zip(grid,grid[1:]):
  samples=[]
  for u,y in product(U,Y):
   x=l+(h-l)*u
   f=alternative(d,x)if negative else [*poly(d,x,y),Z]
   samples.append([(1+d['W_y']*y)*t for t in [1,C*x,C*y,3200*(x-H)**2+1300*(y-H)**2,*f]])
  span=[[sum(i*j for i,j in zip(v,r))for v in zip(*samples)]for r in W]
  assert all(r[0]>0 for r in span)
  if poles:
   assert poles[-4:]==span[:4];span=span[4:]
  poles+=span
 return dict(degree=[4,3],x_knots=[Z]*5+[v for v in grid[1:-1] for _ in range(4)]+[O]*5,
  y_knots=[0]*4+[1]*4,columns=['W','WX','WY','WZref','Wb','Ws','Wu','Wv','Wuv','Wss'],poles=poles)
def main():
 d=read('Dev33.json')[0]
 write('Shell33.json',[build(d),build(d,True)])
if __name__=='__main__':main()
