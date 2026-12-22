"""Sampling comparison only. Counts from BrepLLM v2 equations 1-2 with the
registered reference proxy. No claim about a trained model or its input reader."""
from Exact30 import *
from math import asinh,pi,sqrt,floor
def allocate(w,b):
 if b==None:
  if max(w)==min(w):return [32]*len(w)
  return [round(32+32*(t-min(w))/(max(w)-min(w)))for t in w]
 # fixed total, reserve one slot per primitive
 z=[(b-len(w))*t/sum(w)for t in w]
 x=[1+floor(t)for t in z]
 for j in sorted(range(len(w)),key=lambda i:(floor(z[i])-z[i],i))[:b-sum(x)]:x[j]+=1
 assert sum(x)==b
 return x
def patch_mass(r,desc):
 l,h,s,t=axis_cuts(r);c=desc['c'];a,b,d=desc['L']
 if l==1:
  I=metric(desc)
  return I(.75)+.75*(I(1.)-I(.75))
 z=float((h-l)*(t-s))
 if l<=a and a+2*d<=h and s<=b and b+2*d<=t:z-=float(3*d*d)
 if l==0 and h==1 and t>=H:z-=pi/16*(1 if t-s==1 else .5)
 return z
def metric(desc):
 r=float(desc['supports'][1][0])/50000
 return lambda t:(t*sqrt(1+(r*t)**2)+asinh(r*t)/r)/2
def edge_mass(p,desc):
 if len(p[-1])==3:return pi/8
 x,y=endpoint(p,0);z,t=endpoint(p,1)
 if x==z:return float(abs(t-y))
 if max(x,z)<=1:return float(abs(x-z))
 I=metric(desc)
 return abs(I(float(x-1))-I(float(z-1)))
def sample(o,m,budget=False):
 areas=[patch_mass(f['register'],m)for f in o['faces']]
 edges=[z['plane']for z in o['edges'].values()]
 lens=[edge_mass(x,m)for x in edges]
 assert min(areas)>0 and min(lens)>0
 Fcnt=allocate(areas,96 if budget else None);Ecnt=allocate(lens,640 if budget else None)
 pts=[];edgepts=[]
 for i,n in enumerate(Fcnt):
  box=o['faces'][i]['register']
  # stratified rows, approximately square, exact count n
  k=max(1,round(sqrt(n)))
  for j in range(k):
   h=n//k+int(j<n%k)
   for l in range(h):pts.append(local(box,(F(2*l+1,2*h),F(2*j+1,2*k))))
 for n,p in zip(Ecnt,edges):
  for i in range(n):edgepts.append(endpoint(p,F(2*i+1,2*n)))
 valid=[z for z in pts if legal(*z,m['c'],m['L'])]
 assert all(legal(*z,m['c'],m['L'])for z in edgepts)
 return dict(face=Fcnt,edge=Ecnt,slots=[len(pts),len(edgepts)],kept=len(valid),
      padding_if64=None if budget else 64*(len(Fcnt)+len(Ecnt))-len(pts)-len(edgepts)),set(valid),set(edgepts)
def main():
 raw,sol,keys=map(load,['Input30.json','Solution30.json','Key30.json'])
 rows=[]
 for j,(run,c,k,v)in enumerate(keys):
  if k!='locked':continue
  a=keys.index([run,c,k,'whole'])
  for fixed in [False,True]:
   fields,X,Y=sample(raw[j],sol[j]['model'],fixed)
   base,H1,H2=sample(raw[a],sol[a]['model'],fixed)
   fields.update(i=j,source=a,fixed=fixed,face_overlap=len(X&H1),edge_overlap=len(Y&H2))
   rows.append(fields)
   if not run:print(j,c,v,'fixed'if fixed else 'default',fields['slots'],len(X),len(X&H1),len(Y&H2))
 dump('Samples30.json',rows)
if __name__=='__main__':main()
