"""Generate legitimate histories and explicit 13-question collisions offline."""
from Audit23 import *
from Receiver23 import samples
import gzip
def generate(body,app=False):
 s=body['summary'];M=s['tau_nm'];h=s['id'];G=F(s['gamma_nm'])
 j,g,H,K=base(h);_,_,X,W=anchor(body);exact=G==F(1,4)
 plan='paired14' if exact else 'trim13'
 T=get('Plan-23.json')[str(M)][plan]['points']
 U=[F(t,65536) for t,v in T[7:13]]
 assert len(set(U))==6
 # Product of the six roots in u, and a v mode vanishing on the first whole line.
 f=[F(1)]
 for a in U:f=[x*(-a)+y*(1-a)for x,y in zip(f+[0],[0]+f)]
 f=[x/comb(6,i)for i,x in enumerate(f)]
 V=axis(j['G'][4],T[0][1])
 a,b=[sum(z*r[i]for i,z in V.items())for r in K]
 c=[b*x-a*y for x,y in zip(*K)]
 assert all(sum(t*c[i]for i,t in axis(j['G'][4],v).items())==0 for v in
   [T[0][1]]+sorted({v for u,v in g['addresses']}))
 assert all(sum(t*f[i]for i,t in axis(j['G'][3],u[0]).items())==0 for u in T[7:13])
 k=[x*y for x,y in product(f,c)]
 assert any(k)
 rho=min(allow/abs(x) for x,allow in zip(k,room(j,X,W))if x)*F(999,1000)
 if not exact:rho/=10**8
 # Select one sign by maximizing over certified geometric witnesses, not via future replies.
 mx=F(-1)
 for t in body['witnesses']:
  uv=list(map(F,t['uv']));d,r=at_q(j,g,X,W,uv)
  inc=dot(k,[z/w for z,w in zip(r,W)])*rho
  val=norm2(d)+2*abs(d[1]*inc)+inc**2
  if val>mx:mx=val;sg=1 if inc*d[1]>0 else -1;spot=uv
 if exact:assert mx>(M+G)**2
 # In the 13-point plan this distinct perturbation also vanishes at all new points.
 step=rho*sg
 if not exact:
  assert F(s['upper_nm'])+max(abs(t*step/w)for t,w in zip(k,W)) < M-G
 Y=[[x,y+t*step/(10**6*w),z]for (x,y,z),w,t in zip(X,W,k)]
 sameH(j,g,H,Y,W)
 assert norm2(at_q(j,g,Y,W,spot)[0])==mx
 if app:
  from Kernel22 import Case,META,send,materialized
  C=Case(META[int(M==50000)])
  send(j,materialized(C,(Y,W)))
 old=samples(j,W,X,g['addresses']);obs=samples(j,W,X,T)
 for i,r in H:assert list(map(round,old[i]))==r
 for i,q in enumerate(T):
  assert at_q(j,g,X,W,[F(t,65536)for t in q])[0]==obs[i]
  assert (obs[i]==at_q(j,g,Y,W,[F(t,65536)for t in q])[0])==(i<13)
 data=[[u,v,r if exact else list(map(round,r))]for (u,v),r in zip(T,obs)]
 R=dict(plan=plan,obs=data,gamma_nm=G,type='ideal'if exact else'rounded')
 aux=dict(tau_nm=M,plan=plan,gamma=G,signed_ratio=str(F(sg*999,1000 if exact else 10**11)),agree=13,
           spot=spot,spot_lower_nm=isqrt(int(mx*10**18))/1e9)
 if exact:
  bad=at_q(j,g,Y,W,[F(t,65536)for t in T[-1]])[0]
  aux.update(q14=T[-1],good_y_nm=float(obs[-1][1]),bad_y_nm=float(bad[1]),
      rounded_good=list(map(round,obs[-1])),rounded_bad=list(map(round,bad)))
 packet=dict(id=h,weights=W,H=H,old=old,run=R)
 if exact:packet.update(alternate14=[*T[-1],bad])
 return packet,aux
def main(app=None):
 if app:
  import sys
  sys.path.insert(0,app)
 payload=[];out=[]
 for a in get('Cubes-23.json'):
  rec,d=generate(a,app)
  payload.append(rec);out.append(d)
  print(d,flush=True)
 from Cases22 import Case,META
 for m in META:
  C=Case(m);X,W=C.physical(F(0));C.ok((X,W))
  old=samples(C.j,W,X,C.menu)
  payload.append(dict(id=C.h,weights=W,H=C.H,old=old,run=dict(plan='zero',obs=[],gamma_nm=0,type='ideal')))
 with (P/'History-23.json.gz').open('wb') as f:
  with gzip.GzipFile(fileobj=f,filename='',mode='wb',mtime=0) as z:z.write(json.dumps(payload,default=str,separators=(',',':')).encode())
 save('Walk-23.json',out)
if __name__=='__main__':
 import sys
 main(*sys.argv[1:])
