"""Offline candidate extraction. SciPy proposes supports only. Use Reject25.py for signoff."""
from Reject25 import *
import numpy as np
from scipy.optimize import linprog
def extract(k):
 g=load('Tracelocal-24.json.gz')[2*k+1];m=(5000,50000)[k]
 t=init(m)
 n=1<<32
 eval32=[max(1,min(n-1,round(F(s)*n)))for s in g['result']['low_corner']]
 q=tuple(F(a,n)for a in eval32)
 orig=g['log']
 obs=[(F(u),F(v))for _,_,u,v,_ in orig]
 Y=np.array([r[-1]for r in orig],float)
 shift=Y[:14]
 assert obs[:14]==anchor
 A=np.array([t.leverage(x)for x in obs],float)
 y=Y-np.array([t.pred(x)for x in obs],float)-A@shift
 a=np.array(t.leverage(q),float)
 p=np.array(t.pred(q),float)+a@shift
 basis=[];pool=[]
 for j in range(3):
  opt=linprog(np.sign(p[j])*a,np.vstack((A,-A)),np.r_[y[:,j]+.5,.5-y[:,j]],bounds=(None,None),method='highs')
  assert opt.success
  rank=[]
  for r in list(np.argsort(-abs(opt.ineqlin.marginals)))+list(range(14)):
   i=int(r%len(obs))
   if i not in rank and np.linalg.matrix_rank(A[rank+[i]])>len(rank):rank.append(i)
   if len(rank)==14:break
  for r in rank:
   if r not in pool:pool.append(r)
  basis.append([pool.index(r) for r in rank])
 rows=[[int(u*N),int(v*N),orig[i][-1]]for i in pool for u,v in [obs[i]]]
 packet=dict(tau=m,eval32=eval32,rows=rows,basis=basis)
 print(k,len(rows),float(lower(t,packet)))
 return packet
if __name__=='__main__':
 from Lab24 import scene
 f={}
 for k in range(2):
  c,_,w,h,_=scene(k)
  f[c.M]=dict(W=w,old=h)
 (P/'Free-25.json.gz').write_bytes(gzip.compress(json.dumps(f,default=str,separators=(',',':')).encode(),mtime=0))
 write('Reject-25.json',[extract(k) for k in range(2)])
