"""Post-selection physical tradeoff: vary one error radius at a time."""
from Ladder32 import *
def main():
 z=read('Dev32.json')[0]
 L=[read('Contrast32.json')[0]['gain']['pair'],read('Cover32.json')[0]['queries'],read('Results32.json')[0]['xy']]
 rows=[]
 for two in L:
  V=[]
  for e in [10,50,100]:
   a,b=0,9999
   while b-a>1:
    r=(a+b)//2
    d=dict(z,rho_um=r)
    if all(guard(d,*p,F(r+1000,C),d['centers'])for p in two) and safe_pair(d,*two,F(e,1000)):a=r
    else:b=r
   V.append(a)
  rows.append(dict(xy=two,eta_pm=margin(z,*two),rho=V))
 r=max(o['rho'][0]for o in rows)+1;d=dict(z,rho_um=r)
 witness=make(d,3,10000,[q for q in sites(d,3,[H])if q[0]!=1])
 print(rows)
 write('Trade32.json',dict(plans=rows,blocked_rho=r,attack=witness))
if __name__=='__main__':main()
