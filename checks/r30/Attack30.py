"""Falsification cases fixed before the second synthetic batch."""
from Exact30 import *
from copy import deepcopy
def corrupt(X):
 e=deepcopy(X);e['faces'][0]['loops'][0][0][1]*=-1;yield 'direction',e
 e=deepcopy(X);p=e['faces'][0]['loops'][0][0][2][0];p[0]+=F(1,10**8);yield 'pcurve',e
 e=deepcopy(X);f=e['faces'][0]['net'][0];f[0][0]=0;yield 'nonpositive',e
 e=deepcopy(X);f=e['faces'][0]['net'][0];f[5][4]+=F(1,10**9);yield 'local change',e
 e=deepcopy(X);f=e['faces'][0]['net'][0]
 for row in f:
  for i in range(len(row)):row[i]*=3
 yield 'per-vertex scaling',e
 e=deepcopy(X);tag=next(iter(e['edges']));e['edges'][tag]['xyz'][0][2][0]+=F(1,10**8);yield '3D edge',e
 e=deepcopy(X);e['faces'][0]['loops'].pop(0);yield 'missing outer loop',e
def stress():
 from Judge30 import solve
 from Shell30 import components
 labels=load('Key30.json');series=load('Input30.json')
 report=[]
 for i,key in enumerate(labels):
  if key[2]!='opposite':continue
  for k,broken in corrupt(series[i]):
   answer=solve(broken)
   assert 'open'in answer,(key,k)
   report.append([i,k,answer['open']])
 assert components(['same','same'],{})==[{0},{1}]
 assert components(['same','different'],{'edge':[(0,1),(1,-1)]})==[{0},{1}]
 # Quadratic-root classification on x in [0,1]. Tangency removes no open interval.
 discs=[]
 for c in [H,F(3,8)]:
  for v in [H,H+R,H+R+F(1,1024),H+R-F(1,1024)]:
   d=R*R-(v-H)**2
   if d==0:
    assert legal(c,v,c,[F(1,16)]*3)
    assert all(legal(c+s*F(1,1024),v,c,[F(1,16)]*3)for s in [-1,1])
   discs.append([c,v,d,'two crossings'if d>0 else 'tangent'if d==0 else 'no contact'])
 dump('Stress30.json',dict(rejections=report,lines=discs))
 print('PASS',len(report),'unsupported or invalid cases, tangency double roots and point-only adjacency')
if __name__=='__main__':stress()
