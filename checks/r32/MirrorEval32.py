"""Offline conservative H oracle. The ranking file was created without access to this evaluator."""
from Audit32 import *
from collections import Counter
def main():
 C=read('Mirror32.json');rows=read('Orders32.json');base=read('Dev32.json')[0]
 origin,other=C['old'];out=[]
 # On x<3/4 there may be an extra open cut. Keep the peak ridge x=1.
 # Some valid sites may be unconfirmed. 0 cannot be used as an exclusion.
 directions=[(a,b)for a,b in product(range(-3,4),repeat=2)if max(abs(a),abs(b))==3]
 for mode in rows:
  d=dict(base,rho_um=mode['rho'])
  radius=F(mode['rho']+d['reserve_um'],100000)
  # grid b=4 and an already certified right address.
  assert legal(d,*other)
  assert all(legal(d,*q)for q in mode['pool'])
  cand=mode['qualifying']
  tab=Counter();cases=[]
  for sign,(a,b) in enumerate(directions):
   for length in [F(1,32),F(3,32),F(5,32)]:
    def allowed(q):
     x,y=q
     # exact sufficient box test. Hidden plane sign is not given to orderer
     return x-radius>F(3,4) or (x-origin[0])*a+(y-origin[1])*b>3*length+radius*(abs(a)+abs(b))
    assert not allowed(origin)and allowed(other)
    n=sum(map(allowed,mode['pool']));hits=[q for q in cand if allowed(q)]
    runs={}
    for name,order in mode['attempts'].items():
     trace=[]
     for q in order:
      trace.append(int(allowed(q)))
      if trace[-1]:break
     why='found' if sum(trace)else 'no_pair' if not cand else 'no_confirmations' if not n else 'none_both' if not hits else 'budget'
     runs[name]=[why,trace]
     tab[name,why]+=1;tab[name,'calls']+=len(trace)
    cases.append(dict(normal=[a,b],distance=length,numH=n,numUseful=len(hits),signatures=runs))
  report=dict(rho=d['rho_um'],candidate_size=len(cand),outcomes=[[k,s,t]for (k,s),t in sorted(tab.items())],cases=cases)
  out.append(report);print(mode['rho'],len(cand),dict(tab))
 write('MirrorResults32.json',out)
if __name__=='__main__':main()
