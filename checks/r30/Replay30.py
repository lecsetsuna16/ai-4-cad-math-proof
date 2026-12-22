"""Physical service and independent threshold check. Target, constants, two possible
domains and fixed *positive* public atlas are visible. No face ID from a private file
is used as a source hint. Normalized (x,y) always means the registered XY projection.
"""
from fractions import Fraction as F
from itertools import product
from Independent30 import read,independent,cube,D
from math import gcd
import json
A=F(1);H=F(1,2)
def hidden(net,s,w,q):
 m=s['model'];assert independent(*q,m)
 hi=[r[0]for r in m['weights']].index(F(8,5));lo=[r[0]for r in m['weights']].index(F(4,5))
 t=(w-F(4,5))*F(5,4);assert 0<=t<=1
 res=[]
 for face in net['faces']:
  l,r,b,h=face['register']
  x=(q[0]-l)/(r-l);y=(q[1]-b)/(h-b)
  if not 0<=x<=1 or not 0<=y<=1:continue
  B=[a*c for a in cube(4,x)for c in cube(3,y)]
  V=[sum(q*((1-t)*a+t*z)for q,a,z in zip(B,m0,m1)) for m0,m1 in zip(zip(*face['net'][lo]),zip(*face['net'][hi]))]
  assert (V[1]/V[0],V[2]/V[0])==(100000*q[0],100000*q[1])
  res.append(V[4]/V[0])
 assert len(set(res))==1
 return res[0]
def pick(visible,known,readz):
 c=known(*visible['J'])
 index=0 if c else 1
 reg=visible['menu'][index]
 count=readz(*reg[:-1])
 return count<=reg[-1]
def replay():
 from Gates30 import compile_cuts
 t=compile_cuts([F(24),F(20)])
 a,b=t['cuts'];q1=(H,F(3,4));q2=tuple(t['physical'])
 boxes=[[0,a,0,b],[a,1,0,b],[0,1,b,H],[0,1,H,1],[1,2,0,1]]
 J=[F(t['J'][1],2**t['J'][0]),F(t['J'][2],2**t['J'][0])]
 public=dict(registered_boxes=boxes,precision=3,gate_K=[24,20],closed_cut=5,common_range=[F(4,5),F(8,5)],
             possible_centres=[H,F(3,8)],radius=F(1,4),J=J,
             menu=[[3,4,4,4],[1,2,7,2]],old_left_3x3=['OUT'if i==j==H else 0 for i,j in product((0,H,1),repeat=2)])
 def position(f,i,j):
  l,r,s,t=boxes[f];return l+(r-l)*F(i,8),s+(t-s)*F(j,8)
 assert [position(*rec[:-1])for rec in public['menu']]==[q1,q2]
 raw,sol,labels=map(read,['Input30.json','Solution30.json','Key30.json'])
 answers=[]
 for run in [0,1]:
  for c,crit in ((H,A),(F(3,8),F(49,57))):
   id=labels.index([run,c,'locked','compiled']);m=sol[id]['model']
   assert all(a==b for a,b in m['weights'])
   for w in [F(4,5),crit-F(1,10**9),crit,crit+F(1,10**9),F(19,20),F(8,5)]:
    trace=[]
    def elig(x,y):
     flag=independent(x,y,m);trace.append(['J',x,y,flag]);return flag
    def readz(f,i,j):
     q=position(f,i,j);v=hidden(raw[id],sol[id],w,q);trace.append(['Z',f,i,j,q,v,round(v)]);return round(v)
    verdict=pick(public,elig,readz)
    assert verdict==(w<=crit)
    old=[]
    for x,y in product((0,H,1),repeat=2):
     old.append(hidden(raw[id],sol[id],w,(x,y))if independent(x,y,m)else 'OUT')
    assert old==public['old_left_3x3']
    answers.append(dict(index=id,w=w,c=c,passed=verdict,trace=trace))
 # Check necessary precision on the given chart ignoring the small L-hole,
 # hence also for every L-hole used by the generator.
 ties=[]
 for p in range(1,4):
  good=[]
  for f,(l,r,b,h) in enumerate(boxes):
   for i,j in product(range(1,2**p),repeat=2):
    x=l+(r-l)*F(i,2**p);y=b+(h-b)*F(j,2**p)
    if (x-F(3,8))**2+(y-H)**2<F(1,16):continue
    side=int(x>=1);z=x-side
    B=4*z*(1-z)*y*(1-y);w=F(49,57)
    v=(20 if side else 24)*w*B/(1+(w-1)*B)
    if v.denominator==2 and v.numerator%4==1:good.append([f,i,j])
  ties.append(good)
 assert ties==[[],[],[[1,2,7]]]
 # Verify both branches of the supplemental developing case without its code.
 assert F(49,256)*24==F(147,32) and F(5)*(256-49)/(19*49)==F(1035,931)
 for w,K in [(F(1035,931),24),(F(49,57),20),(F(49,57),24)]:
  for j in (1,3,5,7,9):
   v=F(j,2);code=v/(w*K-(w-1)*v)
   assert code.denominator&(code.denominator-1)
 # A 34-bit re-rounding loses the critical tie. Inspect exact ideal and re-rounded value.
 q=tuple(F(round(z*2**34),2**34)for z in q2)
 val=hidden(raw[id],sol[id],F(49,57),q)
 assert val!=F(5,2)
 for name,Object in [('Visible30.json',public),('Trace30.json',answers)]:
  (D/name).write_text(json.dumps(Object,default=str,indent=1),encoding='utf8')
 print('PASS raw replay',len(answers),'threshold sites',ties,'34bit',q,'difference from tie',val-F(5,2),float(val-F(5,2)))
if __name__=='__main__':replay()
