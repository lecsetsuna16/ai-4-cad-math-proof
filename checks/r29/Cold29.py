"""Pipeline. Input and output are positional lists or one anonymous job.
The selector does not read keys, case names, earlier plans or simulated replies.
"""
from Core29 import *
from Select28 import prepare,price,verify_chart
from Discover28 import gamma
import json,sys,time
def search(M):
 candidates=[];num=0
 # The old finite directory, searched again for each input.
 for t in combinations([F(i,2)for i in range(1,10,2)],2):
  for s in [F(x,10**6)for x in (10020,10100,10400)]:
   try:W=prepare(M,t,s)
   except (ValueError,ArithmeticError):continue
   for K,g,b,e in product(range(3,28,2),[16,32],[7500,8000,9000],[15,16,17,0]):
    num+=1
    why,P=price(M,W,15,34,K,K//2,g,F(1,b),e)
    if P:candidates.append(P)
 for P in sorted(candidates,key=lambda p:(p['budget'],p['radius'],p['K'],p['g'],p['beta'])):
  X=verify_chart(P)
  if X:
   a,b=X['bands']
   R=(a['width']+b['width']/2+a['err']+b['err'])/X['gain']
   need(X['radius']<gamma and R<gamma,'margin')
   return dict(chart=X,tested=num,accuracy=len(candidates),promise_radius=R)
 raise ValueError('no chart certificate')
def cold(inp,mode='intrinsic',find=True):
 stage='geometry'
 try:
  H,w,Z,out=coeff(inp,mode)
  H=[dict(sorted(p.items()))for p in H]
  stage='direction';m,r=derive(H,w,Z)
  if m.n==3:need(not m.R,'sparse')
  out.update(rank=r,aux_box=m.corners)
  if find:
   stage='search'
   out.update(search(m))
  out['state']='proved'
  return out
 except (ArithmeticError,ValueError,AssertionError,TypeError,KeyError,IndexError,StopIteration)as err:
  return dict(state='open',stage=stage,reason=type(err).__name__+' '+str(err))
def main():
 # --all writes all arms, clocks are kept outside the mathematical result.
 rows=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))
 allm='--all'in sys.argv
 if not isinstance(rows,list):
  print(json.dumps(cold(rows),default=str));return
 result=[];times=[]
 for i,y in enumerate(rows):
  modes=('raw','cancel','intrinsic') if allm else ('intrinsic',)
  bank={};dt={}
  for label in modes:
   start=time.perf_counter();r=cold(y,label,'--rank'not in sys.argv)
   dt[label]=round(time.perf_counter()-start,6);bank[label]=r
  result.append(bank);times.append(dt)
  if '--quiet'not in sys.argv:
   print(i,[(k,r.get('rank',{}).get('minimum_arc_rank',r.get('reason')),r.get('chart',{}).get('budget'))for k,r in bank.items()],flush=True)
 Path(sys.argv[2]).write_text(json.dumps(result,default=str,separators=(',',':')),encoding='utf8')
 if '--time'in sys.argv:Path('Time29.json').write_text(json.dumps(times),encoding='utf8')
if __name__=='__main__':main()
