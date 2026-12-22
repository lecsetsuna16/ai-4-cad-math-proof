"""Sequential replay. No generator or actual source available here."""
from Plan25 import *
def replay(m,log):
 c=Frame(m).norm()
 D=load('Free-25.json.gz')[str(m)]
 w=list(map(F,D['W']));h=[list(map(F,r))for r in D['old']]
 p=106 if m==5000 else 112
 t=iter(log)
 def ask(q):
  _,_,u,v,z=next(t)
  if (F(u),F(v))!=q:raise ValueError('unexpected query')
  return z
 H,S=start(c,w,h,ask,p)
 r=solve25(H,S,p,F(1,4),'review')
 assert next(t,None)is None
 assert json.loads(json.dumps(S.log,default=str))==log
 return r
def main():
 for row in load('TraceN-25.json.gz'):
  s=row['summary'];m=s['tau_nm']
  r=replay(m,row['log'])
  assert json.loads(json.dumps(r,default=str))==row['result']
  print(m,len(row['log']),r['depths'],r['label'],list(map(lambda t:float(F(t)),r['E_interval'])),flush=True)
if __name__=='__main__':main()
