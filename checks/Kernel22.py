"""New certificate on the actual public N15 frames. No position or weight mutation of the decoder."""
from Cases22 import *
SID=(F(63,50),F(63,50),F(5000,3969))
def sign(z):return 1 if z>=0 else -1
def amplitude(C,P0,W):
 # Every single-axis perturbation below this magnitude (in nm, before weight division)
 # stays strictly inside the same body-centered cell.
 L=1
 for p,q in zip(P0,C.Q[0]):
  R=[abs(x-y)*10**6/(a*F(6,5)*C.M)for x,y,a in zip(p,q,SID)]
  L=min(L,F(1,2)-max(R),F(3,4)-sum(R))
 assert L>0
 return int(C.M*L*F(6,5)*min(SID)*min(W)*F(19,20))
def coords(Z,c,row,component,delta):
 X,W=Z
 Y=[list(p)for p in X]
 js=range(len(X))if row=='all'else range(19*row,19*row+19)
 for i in js:Y[i][component]+=delta*c[i%19]/(10**6*W[i])
 return Y,W
def slot(C,index,r,x):
 return (x-C.Q[0][index][r])*10**6/(C.M*F(6,5)*SID[r])+F(1,2)
def materialized(C,Z):
 X,W=Z;t=F(C.M,10**6)
 return [[(w/b-1)*(1<<44)for w,b in zip(W,C.Q[1])],
   [[(x-y)*(1<<36)/t for x,y in zip(p,q)]for p,q in zip(X,C.Q[0])]]
def shiftbase(C,s,shift):
 X,W=C.physical(s)
 return [[x+d/10**6 for x,d in zip(p,shift)]for p in X],W
def witnesses(C,name,gamma,gap,app):
 shift=[F(1,300),-F(1,375),F(1,450)] if name=='thin' else [F(0)]*3
 s=C.find(gap,shift);Z=shiftbase(C,s,shift);X,W=Z;C.ok(Z)
 bound=envelope(C,Z,C.M-gamma)
 N,rs,J=kernels(C);um=rows(C.j['G'][3],[C.wit[0]])[0]
 A=amplitude(C,*Z);d=C.witness(Z)
 D=sum(um[i]*J[r]*W[19*i+r]for i,r in product(range(7),range(19)))
 assert min(um)>0 and D>0 and A>0
 if app:send(C.j,materialized(C,Z))
 settings=[]
 if name=='wide':
  settings.append(('all',max(range(19),key=lambda k:mvec(N[k],J)),0))
 else:settings=list(product(range(7),range(19),range(3)))
 limits=[]
 for i,t,r in settings:
  c=N[t];v=sign(d[r])*A
  h=mvec(c,J)*v*(1 if i=='all' else um[i])/D
  if name=='thin':
   # In the same invisible direction reduce the amplitude until the next halving no longer suffices.
   f=2*d[r]*h;b=h*h;z=(C.M+gamma)**2-norm2(d)
   l=lcm(f.denominator,b.denominator,z.denominator)
   f,b,z=int(f*l),int(b*l),int(z*l)
   a=1
   while b+f*(2*a)>z*(2*a)**2:a*=2
   v=F(v,a);h/=a
  vec=list(d);vec[r]+=h
  assert norm2(vec)>(C.M+gamma)**2
  limits.append(dict(row=i,omitted=t,axis=r,step_nm=v,lower_nm=root(norm2(vec),12)))
 low=min(limits,key=lambda a:F(a['lower_nm']))
 # Every claimed alternative is rechecked from its physical poles in Audit22.
 # Here also evaluate the hardest one directly, without the increment formula.
 Y=coords(Z,N[low['omitted']],low['row'],low['axis'],low['step_nm'])
 C.ok(Y);assert root(norm2(C.witness(Y)),12)==low['lower_nm']
 if app:send(C.j,materialized(C,Y))
 assert all(all(mvec(row,c)==0 for c in N)for row in rows(C.j['G'][4],C.Y))
 assert all(c[t]==0 and max(map(abs,c))==1 and mvec(c,J)>0 for t,c in enumerate(N))
 altData={}
 if name=='wide':
  other=nm(C.witness(Y))
  altData=dict(other_witness_nm=other,anchor_witness_nm=nm(d),jump_at_witness=other!=nm(d))
  for a in C.menu:
   # Representative exact equality; direct independent verification also tests the nullspace.
   assert delta(C.g,Y,C.Q,a)==delta(C.g,Z,C.Q,a)
 print(C.M,name,'s',s,'wmin',float(min(W)),'amplitude nm',A,'upper',bound['upper_nm'],
    'bounds minimum',low,'different rounded witness',altData.get('jump_at_witness'),flush=True)
 return dict(s=s,shift_nm=shift,gamma_nm=gamma,amplitude_nm=A,minimum_weight=min(W),witness_nm=d,
   good_certificate=bound,alternatives=limits,hardest=low,**altData)
def main(app=None):
 if app:sys.path.insert(0,str(Path(app).resolve()))
 samples={}
 for m in META:
  C=Case(m);N,rs,J=kernels(C)
  tests={}
  for k,g,gap in [('wide',F(1,4),F(3,10)),('row',F(1,10**7),F(14,10**8)),('thin',F(1,10**7),F(14,10**8))]:
   tests[k]=witnesses(C,k,g,gap,app)
  tests.update(id=C.h,H=C.H,uv=C.uv,pivots=rs,distinct_u=C.X,distinct_v=C.Y,
    mode_value_range=[min(mvec(c,J)for c in N),max(mvec(c,J)for c in N)])
  samples[C.M]=tests
 save('Kernel-22.json',samples)
if __name__=='__main__':main(*sys.argv[1:])
