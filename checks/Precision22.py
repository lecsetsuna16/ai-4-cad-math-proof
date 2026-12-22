"""Specific-pair diagnostic. New readings in this file are all simulated."""
from Cases22 import *
def sub(x,k):
 n=1<<k
 return min(n-1,(x-round(x)+F(1,2))*n//1)
def code(x,k):return (round(x),sub(x,k))
def cell(a,b,k):
 d=1<<k
 return min(d-1,(a*d)//1)!=min(d-1,(b*d)//1)
def external(C,Z):
 from packetproof.geometry import loop_channel
 from weightaudit.review_math import pieces,sample
 def evaluate(B,x):
  a,b=[v/65536 for v in map(F,x)]
  p=next(p for p in B if p[0][0]<=a<=p[0][1]and p[0][2]<=b<=p[0][3])
  return sample(p,a,b)
 Q=pieces(source(C.j,*C.Q));H=pieces(source(C.j,*Z))
 mask=loop_channel(C.g['T'],tuple(C.g['periodic']))
 for a in [*C.menu,C.wit]:
  assert mask.point(*[F(i,65536)for i in a])[0]=='in'
  d=[(x-y)*10**6 for x,y in zip(evaluate(H,a),evaluate(Q,a))]
  assert tuple(d)==delta(C.g,Z,C.Q,a)
def main(app=None,reference=None):
 output={};rows=[];pairs={};caps=[];channels=[]
 for meta in META:
  C=Case(meta);M=C.M;t=M//1000;Z=[C.physical(s)for s in C.original]
  for i,z in enumerate(Z):
   C.ok(z);a=Audit(C.j,C.g);a.enc(C.z(C.original[i]),C.H)
   if app:send(C.j,C.z(C.original[i]));external(C,z)
  Q=C.witness(Z[0]);V=C.witness(Z[1])
  assert norm2(Q)<M*M<norm2(V)
  result=envelope(C,Z[0],F(M))
  assert norm2(Q)<=F(result['upper_nm'])**2<M*M
  pairs[t]={};peak=0;diffs=[]
  for i,u in enumerate(C.menu):
   x,y=[delta(C.g,z,C.Q,u)for z in Z]
   assert x!=y and nm(x)==nm(y)
   for l,s in enumerate(C.original):
    w=a.at(C.z(s),i)
    assert tuple(F(v*M,w[-1])for v in w[:3])==[x,y][l]
   peak=max(peak,max(map(abs,(a-b for a,b in zip(x,y)))))
   if i in C.real and tuple(C.real[i])!=nm(x):diffs.append(u)
   pairs[t][tuple(u)]=(x,y,i in C.Hs)
   rows.append(dict(tau_um=t,u_65536=u[0],v_65536=u[1],pass_x_nm=round(x[0]),pass_y_nm=round(x[1]),pass_z_nm=round(x[2]),
    fail_x_nm=round(y[0]),fail_y_nm=round(y[1]),fail_z_nm=round(y[2]),in_actual_prefix=int(i in C.Hs)))
   for r in range(3):
    k=next((k for k in range(1,81)if code(x[r],k)!=code(y[r],k)),None)
    m=next((k for k in range(1,81)if round(x[r]*(1<<k))!=round(y[r]*(1<<k))),None)
    channels.append(dict(tau_um=t,i=i,u=u[0],v=u[1],axis='XYZ'[r],in_H=int(i in C.Hs),nested=k,replaced=m))
  # The optional weight channel starts inside the nominal decoded closed cell.
  depth={}
  for i,(lo,mid,hi)in enumerate(C.j['w']):
   if lo==hi or Z[0][1][i]==Z[1][1][i]:continue
   x,y=[(z[1][i]*C.j['wscale']-lo)/(hi-lo)for z in Z]
   k=next(k for k in range(1,200)if cell(x,y,k))
   depth[i]=k
  output[t]=dict(id=C.h,H=C.H,parameters=C.original,uv=C.uv,good_at_spot_nm=root(norm2(Q)),
    bad_lower_nm=root(norm2(V)),maximum_axis_nm=str(peak),other_real_diff=diffs,upper=result,
    W_first=min(depth.values()),weight_slots=depth)
  print(t,'pass upper',result['upper_nm'],'bad lower',root(norm2(V)), 'max axis',float(peak),'weight depth',min(depth.values()),'other conflicts',len(diffs),flush=True)
 for kind in ['nested','nearest']:
  prev={t:set()for t in pairs};cumulative={t:set()for t in pairs}
  for k in range(45):
   info={};ids={};single={}
   for t,T in pairs.items():
    def fn(z):return code(z,k)if kind=='nested'else round(z*(1<<k))
    B={(q,a)for q,(x,y,h)in T.items()for a in range(3)if fn(x[a])!=fn(y[a])}
    A={q for q,_ in B}; cumulative[t]|=A
    assert kind!='nested'or prev[t]<=A
    info[t]=dict(tau_um=t,mode=kind,k=k,locations=len(A),scalar_channels=len(B),original_five=sum(T[q][2]for q in A),
       lost_since_k_minus_1=len(prev[t]-A),history_union=len(cumulative[t]))
    if k==1 and kind=='nested':output[t]['level_one']=[[q,'XYZ'[r]]for q,r in B]
    ids[t]=A;single[t]=B;prev[t]=A
   for t,I in info.items():
    caps.append(dict(**I,shared_addresses=len(ids[5]&ids[50]),shared_axis_address=len(single[5]&single[50])))
  for t in [5,50]:
   subset=[v for v in caps if v['mode']==kind and v['tau_um']==t]
   K=min(v['k']for v in subset if v['original_five'])
   B=min(v['k']for v in subset if v['shared_axis_address'])
   output[t][kind+'_first_on_H']=K;output[t][kind+'_common_axis']=B
   print(t,kind,'H',K,'common scalar',B)
 if reference:
  def same(f,records):
   old=list(csv.DictReader((Path(reference)/f).open(encoding='utf-8-sig')))
   def conv(d):return tuple(str(s)for s in d.values())
   assert len(old)==len(records)and set(map(conv,old))==set(map(conv,records))
  same('N15-extra-precision.csv',[r for r in caps if r['k']<=12])
  same('Review21-identical.csv',rows)
  print('PASS direct comparison with 52 depth rows and 578 individual positions')
 csvout('Original-22.csv',rows);csvout('Precision-22.csv',caps)
 csvout('Channels-22.csv',channels);save('Regression-22.json',output)
if __name__=='__main__':
 if len(sys.argv)>1:sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
 main(*sys.argv[1:])
