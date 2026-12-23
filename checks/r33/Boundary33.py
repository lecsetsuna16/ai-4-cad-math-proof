"""Exact strict-right germ in a star of two single-variable probes and a shared bilinear one."""
from Audit33 import *
def positive(d,L,M,j,step): # signed outer leaf at s=0 or 0+
 T=d['nuisance'];e=d['eta_um']
 out={}
 for k in range(-6,7):
  hi=[];lo=[]
  for r in L:
   g=r[j]*M
   assert g>0 and r[5-j]==r[4]==0
   hi.append(((k+H+e-r[0])/g,-step*r[1]/g))
   lo.append(((k-H-e-r[0])/g,-step*r[1]/g))
  a,b=min(lo),max(hi);l,h=max(a,(-T,Z)),min(b,(T,Z))
  if l<h or l==h and k%2==0:out[k]=(l,h,k%2==0 or a<l,k%2==0 or b>h)
 return out
def joint(d,plan,step):
 L,C,R=[corners(d,w)for w in plan[:3]]
 i,j=plan[3:];e=d['eta_um']
 P=positive(d,L,i,2,step);N=positive(d,R,j,3,step)
 def A(W,u,v):
  a,b,c,f,h=W;x,y=u;l,r=v
  return (a+i*c*x+j*f*l+h*i*j*x*l,step*b+i*c*y+j*f*r+h*i*j*(x*r+y*l),h*i*j*y*r)
 out=[]
 for (k,(l,u,a,b)),(n,(s,t,c,h))in product(P.items(),N.items()):
  M=min(A(w,u,t)for w in C);V=max(A(w,l,s)for w in C)
  for r in range(-6,7):
   lo=(r-H-e,Z,Z);hi=(r+H+e,Z,Z)
   if (M<hi or M==hi and b and h and r%2==0)and (V>lo or V==lo and a and c and r%2==0):
    out.append((k,r,n))
 return set(out)
def main():
 d=read('Dev33.json')[0];p=read('Choice33.json')[0][-1]['plan'];g=d['gamma'];e=d['eta_um']
 a,h=[set(projection(d,p[:3],s,e))for s in (-g,g)]
 z,r=[joint(d,p,i)for i in [0,1]]
 assert z==set(projection(d,p[:3],Z,e))
 out={'low_to_positive':sorted(a&r),'zero_to_high':sorted(z&h),'differ':sorted(z^r)}
 print(out)
 write('Boundary33.json',out)
if __name__=='__main__':main()
