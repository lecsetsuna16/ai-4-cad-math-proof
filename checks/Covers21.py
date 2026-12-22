"""Independent verification of the continuous release test. No optimizer import."""
from Audit20 import F,comb,lcm,isqrt,dec,check_geo,splitcache,at,k,safe_charts,verify,U,P,json
def original(j,T):
 # Lift the contribution of each physical pole separately.
 m,n=len(T)-1,len(T[0])-1
 length=len(j['X']);w=[p[1]for p in j['w']]
 X=j['X'];V=[]
 for i,r in enumerate(T):
  for l,L in enumerate(r):
   a=[(i,t*w[i])for i,t in L]
   V.append((i,l,a,sum(b for _,b in a),[sum(X[t][h]*b for t,b in a)for h in range(3)]))
 # columns grouped d0, C0x,C0y,C0z, d1, C1x,...
 B=[[[0]*(4*length)for _ in range(2*n+1)]for _ in range(2*m+1)]
 for i,l,_,D,Y in V:
  for u,v,A,_,_ in V:
   row=B[u+i][v+l]
   for p,t in A:
    row[4*p]+=t*D
    for a in range(3):row[4*p+1+a]+=t*(X[p][a]*D-Y[a])
 M=lcm(*(comb(2*m,i)for i in range(2*m+1)))*lcm(*(comb(2*n,t)for t in range(2*n+1)))
 return [[[x*(M//(comb(2*m,i)*comb(2*n,t)))for x in c]for t,c in enumerate(r)]for i,r in enumerate(B)]
def check(c,replace=None):
 h=c['id'];j=U['jobs'][h];g=U['geo'][j['geom']]
 check_geo(j,g,h)
 assert not j['D']and len(c['history'])==1
 a,r,_=c['history'][0]
 if replace is not None:r=replace
 assert a in g['addresses']
 T=F(j['t'],1000);M=j['t']*1000
 X,w=dec(j);x,alpha=at(g,a,X,w)
 mu=[[(F(y,M)+(z-u)/T)*s for y,z,u in zip(r,x,p)]for s,p in zip(alpha,X)]
 L=[(F(l,b),F(u,b))for l,b,u in j['w']]
 eps=sum(u*s for s,(l,u)in zip(alpha,L))/(2*M)
 def upper(row,mults):
  assert not mults or len(mults)==1 and mults[0][0]==0
  v=F(mults[0][1],65536)if mults else F(0)
  total=sum(row[::4]);assert total>0
  lo=[F(0)]*3;hi=[F(0)]*3;d=b=F(0)
  for i,(left,right)in enumerate(L):
   if not row[4*i]and not v*alpha[i]:continue
   rho=F(row[4*i],total);assert rho>=0
   d+=rho*left
   b+=abs(rho-v*alpha[i])*right
   for a in range(3):
    t=F(row[4*i+a+1],total*j['unit'])/T+v*mu[i][a]
    lo[a]+=min(t*left,t*right);hi[a]+=max(t*left,t*right)
  assert d>0
  if v==0:b=d
  x,y,z=sorted((max(abs(l),abs(h))+eps*abs(v) for l,h in zip(lo,hi)),reverse=True)
  return (x*x+y*y+z*z+2*k*b*(2*x+y)+5*k*k*b*b)/d**2,abs(v)*eps*2/d
 assert {i for i,_,_ in c['leaves']}==safe_charts(g)
 peak=0;tests=0;radius=None
 for i in safe_charts(g):
  tree=splitcache(original(j,g['charts'][i][1]))
  todo={p:dict(a)for n,p,a in c['leaves']if i==n}
  def run(path):
   nonlocal peak,tests,radius
   if path not in todo:
    assert any(u.startswith(path)for u in todo)
    run(path+'0');run(path+'1');return
   q=todo.pop(path);r=[x for y in tree(path)for x in y]
   for l,row in enumerate(r):
    t,slope=upper(row,q.get(l,[]));tests+=1
    assert t<=1,(l,float(t));peak=max(peak,t)
    if slope:
     low=0;high=int(1/slope)+1
     while high-low>1:
      n=(high+low)//2
      if t<=(1-n*slope)**2:low=n
      else:high=n
     radius=low if radius is None else min(radius,low)
  run('');assert not todo
 print('PASS untied',h[:12],r,'cells',tests,'nm <=',isqrt(int(peak*M*M))+1,'safe reply ball nm',radius)
if __name__=='__main__':
 for c in json.loads((P/'Covers-21.json').read_text()).values():
  if U['jobs'][c['id']]['D']:verify(c)
  else:check(c)
 check(json.loads((P/'Predicted-21.json').read_text()))
