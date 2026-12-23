"""Regenerate the previous holdout's physical bands. Map compiler sees no old sites."""
from Precision32 import extrema,rn
from Map32 import *
def endpoints(d,c):
 r=d['radius'];K=d['K']
 M=(H-r*r)**2 if c==H else H**2-(r-F(1,8))**2
 return [min(t*(1-b)/(b*(k-t))for b,k in zip((M,H**2),K))for t in [5-d['gamma'],5,5+d['gamma']]]
def bounds(k,N,D,w,e):
 u=w.numerator;b=w.denominator
 num=k.numerator*u*N;den=k.denominator*(D*b+N*(u-b))
 return (num*e.denominator+den*e.numerator,den*e.denominator)
def seek(d,b):
 n=1<<b
 assert d['rho']==1
 cuts={}
 for i,c in enumerate(d['centres']):
  p,t,r=endpoints(d,c)
  for name,s,v in [('lo',p,t),('hi',t,r)]:
   L=[]
   for j,k in enumerate(d['K']):
    for x,y in product(range(1,n//2+1),repeat=2):
     (lo,hi),D=extrema(x,y,n,1)
     a,g=bounds(k,hi,D,s,d['eta'])
     h,l=bounds(k,lo,D,v,-d['eta'])
     u=rn(a,g);upper=rn(h,l)if name=='hi' else (2*h+l)//(2*l)
     if u>=upper:continue
     for m,w in product(sorted({x,n-x}),sorted({y,n-y})):
      X=j+F(m,n);Y=F(w,n);R=F(1001,C)
      if min(X,2-X,Y,1-Y,abs(X-1))<=R or X+R>=F(7,4) and Y+R>=F(3,4):continue
      if X+R>=F(1,20) and X-R<=F(3,16) and Y-R<=F(3,16):continue
      if any(max(Z,abs(X-cc)-R)**2+max(Z,abs(Y-H)-R)**2<=d['radius']**2 for cc in d['centres']):continue
      L.append((min(u+H-F(a,g),F(h,l)-u-H),(X,Y),u))
   cuts[str(i)+name]=sorted(L,key=lambda t:(-t[0],t[1]))
 return cuts
def main():
 z=read('Legacy32.json')
 low=seek(z,8);L=seek(z,9)
 assert any(not k for k in low.values())and all(L.values())
 for j,items in enumerate(product(*L.values())):
  chart=compilemap([k[1] for k in items],1,9,16,2)
  if chart:break
 assert chart
 print('counts',list(map(len,low.values())),list(map(len,L.values())),j+1,chart['p'],chart['stretch'],len(chart['head']))
 print(items)
 write('Repair32.json',dict(count8=list(map(len,low.values())),count9=list(map(len,L.values())),tested=j+1,gates=dict(zip(L,items)),chart=chart))
if __name__=='__main__':main()
