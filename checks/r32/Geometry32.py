"""Build a pair of rational tensor-product Bernstein patches with one common s,t."""
from Design32 import *
from math import comb
def basis(n,u):return [comb(n,i)*u**i*(1-u)**(n-i)for i in range(n+1)]
def invert(rows):
 n=len(rows)
 a=[row+[O if k==i else Z for k in range(n)]for i,row in enumerate(rows)]
 for j in range(n):
  h=next(k for k in range(j,n)if a[k][j]);a[j],a[h]=a[h],a[j]
  a[j]=[x/a[j][j]for x in a[j]]
  for k in range(n):
   if k!=j:a[k]=[v-a[k][j]*t for v,t in zip(a[k],a[j])]
 return [row[n:]for row in a]
def grid(d,i):
 L=[];V=[]
 for j,k in product(range(5),range(4)):
  u=F(j,4);v=F(k,3)
  x=2*u;y=(v+i)/2;r=5000*(x-1)**2+(2500+1500*i)*(y-H)**2
  w=1+d['q']*y
  L.append([a*b for a,b in product(basis(4,u),basis(3,v))])
  V.append([c*w for c in (1,C*x,C*y,r,*coeff(d,x,y))])
 P=[[sum(a*b for a,b in zip(p,k))for k in zip(*V)]for p in invert(L)]
 assert all(x[0]>0 for x in P)
 return P
def main():
 d=read('Dev32.json')[0]
 nets=[grid(d,i)for i in range(2)]
 assert nets[0][3::4]==nets[1][0::4]
 write('Net32.json',dict(fields=['W','WX','WY','WZref','Wb','Wa','Wc'],degrees=[4,3],unit='um',shared=['s','t'],panels=nets))
if __name__=='__main__':main()
