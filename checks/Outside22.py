"""Post-hoc change of interface for the wide pairs. This is NOT a measured trial."""
from Kernel22 import *
def over(v,M):return sum(max(0,2*abs(x)-1)**2 for x in v)>(2*M)**2
def main(app=None):
 if app:
  sys.path.insert(0,str(Path(app).resolve()))
  from packetproof.geometry import loop_channel
  from weightaudit.review_math import pieces,sample
 details=[]
 for meta in META:
  C=Case(meta);g=C.g;M=C.M
  N,p,J=kernels(C)
  v=readj('Kernel-22.json')[str(M)]['wide']
  z=C.physical(F(v['s']))
  mode=v['alternatives'][0]
  y=coords(z,N[mode['omitted']],mode['row'],mode['axis'],mode['step_nm'])
  # The first hit in Chebyshev rings around a known offline witness.
  center=[round(t)for t in C.wit]
  def seek():
   for d in range(5):
    for i,k in product(range(-d,d+1),repeat=2):
     if max(abs(i),abs(k))!=d:continue
     addr=[center[0]+i,center[1]+k]
     assert addr not in C.menu and min(addr)>100 and max(addr)<65436
     v=delta(g,y,C.Q,addr)
     if over(nm(v),M):return addr
  q=seek();assert q
  r=[nm(delta(g,f,C.Q,q))for f in [z,y]]
  if app:
   a,b=[F(x,65536)for x in q]
   assert loop_channel(g['T'],tuple(g['periodic'])).point(a,b)[0]=='in'
   def read0(Z):
    p=next(p for p in pieces(source(C.j,*Z))if p[0][0]<=a<=p[0][1]and p[0][2]<=b<=p[0][3])
    return sample(p,a,b)
   ref=read0(C.Q)
   for f,r1 in zip([z,y],r):
    assert nm([10**6*(z-w)for z,w in zip(read0(f),ref)])==r1
  assert not over(r[0],M) and over(r[1],M)
  # Two entire additional v-levels at 7 u addresses suffice for equality of
  # the surfaces if weights are known. Rank only gives necessity for reconstruction.
  piv=[]
  for u in [x for x in range(512,65536,1024)if x not in C.Y]:
   row=rows(C.j['G'][4],[u])[0]
   piv.append([u,mvec(row,N[0]),mvec(row,N[1])])
  # Invariant under a change of coordinates of this 2D kernel.
  a,b=max(combinations(piv,2),key=lambda x:abs(x[0][1]*x[1][2]-x[0][2]*x[1][1]))
  uu=C.X[::2][:7];vv=C.Y+[a[0],b[0]]
  assert len(echelon(rows(C.j['G'][4],vv))[0])==19
  if app:
   mask=loop_channel(g['T'],tuple(g['periodic']))
   for i,j in product(uu,[a[0],b[0]]):assert mask.point(F(i,65536),F(j,65536))[0]=='in'
  details.append(dict(tau_nm=M,posthoc_address=q,good_nm=r[0],bad_nm=r[1],
         lower_sq_times_4=sum(max(0,2*abs(x)-1)**2 for x in r[1]),
         ideal_supplement_u=uu,ideal_supplement_v=[a[0],b[0]]))
  print(details[-1])
 save('Outside-22.json',details)
if __name__=='__main__':main(*sys.argv[1:])
