"""Independent raw integer-grid search. No inverse bands, chart or decision module.
Physical cell extrema evaluated on both strips; all sign-reflections tested.
"""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from math import lcm
import json
D=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('enable checks')
def q(v):return F(v)
def load(name):return json.loads((D/name).read_text(encoding='utf8'))
def even(x,y):
 d,r=divmod(x,y)
 return d+int(r*2>y or r*2==y and d%2)
def rn(code):return even(code.numerator,code.denominator)
def K0(z):return list(map(q,z['K']))
def peak(z,c,w):
 R=q(z['radius']);k,h=K0(z)
 # at a circle diagonal in case 0, and at the rightmost tip in case 1
 v=F(1,4)-R**2+R**4 if c==0 else (F(3,8)+R)*(F(5,8)-R)
 return max(k*v*w/(1+v*(w-1)),h*w/(3+w))
def weights(z,c):
 K,H=K0(z);R=q(z['radius'])
 A=(1-2*R**2)**2/4 if c==0 else F(1,4)-(R-F(1,8))**2
 g=q(z['gamma'])
 a=[]
 for t in [5-g,F(5),5+g]:
  w=min(3*t/(H-t),t*(1/A-1)/(K-t))
  assert peak(z,c,w)==t
  a.append(w)
 return a
def ends(z,k):
 l,t,r=weights(z,int(k[0]))
 if k.endswith('lo'):return l,t
 if k.endswith('hi'):return t,r
 return l,r
def frame(z,n):
 rho=q(z['rho'])/100000;m=q(z['reserve'])/100000+rho
 radius=q(z['radius']);d=lcm(n,80,rho.denominator,m.denominator,radius.denominator)
 return d,d//n,int(d*rho),int(d*m),int(d*radius)
def eligible(x,y,g,arms):
 d,_,_,s,r=g
 if not(s<x<2*d-s and s<y<d-s and abs(x-d)>s):return False
 if x+s>=7*d//4 and y+s>=3*d//4:return False
 if x+s>=d//20 and x-s<=3*d//16 and y-s<=3*d//16:return False
 return all(max(abs(x-(4-j)*d//8)-s,0)**2+max(abs(y-d//2)-s,0)**2>r*r for j in arms)
def codes(K,w,eta,D):
 # code(q) = ((K*w + eta*(w-1))*P + eta*D)/(D + (w-1)*P), q=P/D
 s=K*w+eta*(w-1);v=w-1
 d=lcm(s.denominator,eta.denominator,v.denominator)
 return int(s*d),int(eta*d)*D,int(v*d),d*D
def run(z,b,k,pair=False):
 # Full scan in folded coordinates. For positive safety reserve, endpoints are outside.
 n=1<<b;g=frame(z,n);d,s,r,_,_=g
 eta=q(z['eta']);w1,w2=ends(z,k)
 forward=k.endswith('lo')and not pair
 if pair and k.endswith('lo'):w2+=F(1,2**90)
 block=[]
 for j in range(1,n//2+1):
  t=j*s
  mn=(t-r)*(d-t+r);h=min(t+r,d//2);mx=h*(d-h)
  block.append((t,mn,mx))
 robust=valid=both=0;best=None;examples=[]
 for side,K in enumerate(K0(z)):
  al,bl,cl,dl=codes(K,w1,eta,d**4)
  au,bu,cu,du=codes(K,w2,-eta,d**4)
  for x,lr,ur in block:
   for y,lv,uv in block:
    N=4*ur*uv;M=4*lr*lv
    L=even(al*N+bl,cl*N+dl)
    a=au*M+bu;h=cu*M+du
    U=(2*a+h)//(2*h) if forward else even(a,h)
    if L>=U:continue
    robust+=1
    for l,t in product({x,d-x},{y,d-y}):
     if not eligible(side*d+l,t,g,[int(k[0])]):continue
     valid+=1
     if not eligible(side*d+l,t,g,[0,1]):continue
     both+=1
     margin=min(L+F(1,2)-F(al*N+bl,cl*N+dl),F(a,h)-(L+F(1,2)))
     if best==None or best<margin:
      best=margin;examples=[side*n+l//s,t//s,L,U]
 return dict(robust_orbits=robust,conditional=valid,common=both,slack=best,example=examples,weights=[w1,w2])
def main():
 report=[]
 for group,sv,ids in [('Dev','DevSol31.json',[0,1,2,3,4,5,6,7,8,9,10,11,12]),('Public','NewSol31.json',range(6))]:
  for i in ids:
   z=load(group+'31.json')[i];s=load(sv)[i]
   b=s['common_b'];lo=s['conditional_from']
   out=dict(group=group,i=i,b=b,conditional=lo,tests={})
   for depth in sorted({b-1,b,lo-1}):
    level=s['levels'][depth-1]
    bag={}
    for k,counts in level['counts'].items():
     t=run(z,depth,k)
     assert all(t[n]==counts[n]for n in ('robust_orbits','conditional','common')),(i,k,t,counts)
     if t['common']:assert q(level['best'][k]['slack'])==t['slack']
     bag[k]=t
    out['tests'][depth]=bag
   critical=min((k for k,r in out['tests'][lo-1].items()if not r['conditional']),key=lambda k:out['tests'][lo-1][k]['robust_orbits'])
   collision=run(z,lo-1,critical,True)
   assert not collision['conditional']
   out['collision']=[critical,lo-1,collision]
   report.append(out)
   print(group,i,lo,b,critical,'lower witness',collision['robust_orbits'],'raw orbits survive before trim',flush=True)
 (D/'GridProof31.json').write_text(json.dumps(report,default=str,indent=1),encoding='utf8')
if __name__=='__main__':main()
