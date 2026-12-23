"""Eliminate a continuous noise parameter at the critical pair, then attack all
adaptive strategies at exact equality. Integer-ladder search remains the proposal."""
from Ladder32 import *
def boundary(d,xy,reply):
 s=-d['gamma'];l,r=reply
 assert l%2==r%2==0
 x,y=[row(d,q,Z)[2]for q in xy]
 # upper faces for both sensors. Sort by their actual collision radius.
 out=[]
 for (a,g,h),(b,i,j) in product(x,y):
  assert h<0<j
  t=(l-r-(a+g*s)+(b+i*s))/(h-j)
  v=max(-O,min(O,t))
  e=max(l-H-a-g*s-h*v,r-H-b-i*s-j*v)
  out.append([e,v])
 return sorted(out)
def main():
 d=read('Dev32.json')[0];plan=read('Results32.json')[0]
 l,r=plan['xy'];pm=plan['eta_pm']
 code=tests(mats(d,l,F(pm+1,10**6)),mats(d,r,F(pm+1,10**6)),True)[0][2]
 assert len(code)==1
 trial=boundary(d,(l,r),code[0]);e,t=trial[0]
 assert pm<e*10**6<pm+1
 attack=make(d,plan['b'],e*10**6)
 print(e,float(e*1000),t,len(attack['attacks']))
 write('Sharp32.json',dict(code=code[0],ties=trial,attack=attack))
if __name__=='__main__':main()
