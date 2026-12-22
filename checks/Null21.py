"""Post-freeze, optional rational repair of public proposals. No real pole or
weight data. Never feeds measured scores. Finds pairs with identical ideal locations."""
from Replay21 import *
from math import gcd
from fractions import Fraction as F
def matrix(a,A,prefix):
 h,p=A
 out=[]
 for k,_ in prefix:
  n=len(h);d,_,r=a.co(k)
  u=a.t*a.j['unit'];y=[0]*3
  L=[(i,z,[c*(1000<<36)+u*q for c,q in zip(Q,p[i])])for i,z,*Q in r]
  D=sum(z*((1<<44)+h[i]) for i,z,x in L)
  Y=[sum(z*((1<<44)+h[i])*x[b]for i,z,x in L)for b in range(3)]
  for t in range(3):
   row=[0]*n
   for i,z,x in L:row[i]=z*(D*x[t]-Y[t])
   g=gcd(*row)or 1
   out.append([r//g for r in row])
 return out
def repair(M,h,b,j,a):
 # corrections are only allowed on a set of already-interior variables
 n=len(h);v=[y-x for x,y in zip(h,b)]
 gap=[min(F(d-l,d)*(1<<44)+q,F(u-d,d)*(1<<44)-q)for q,(l,d,u)in zip(b,j['w'])]
 ids=[k for k in range(n)if gap[k]>1000]
 U=[ [x[i]for i in ids]+[-sum(t*w for t,w in zip(x,v))]for x in M]
 live=[];idx=0
 for t in range(len(U)):
  r=U[t];ix=[k for k in range(len(ids))if r[k]]
  if not ix:
   if r[-1]:return None
   continue
  p=max(ix,key=lambda k:abs(r[k])*gap[ids[k]])
  live.append((p,t))
  for l in range(t+1,len(U)):
   if not U[l][p]:continue
   z=[r[p]*w-U[l][p]*x for x,w in zip(r,U[l])]
   d=gcd(*z)or 1
   U[l]=[v//d for v in z]
 V=[F(0)]*len(ids)
 for p,l in reversed(live):
  V[p]=(U[l][-1]-sum(v*w for v,w in zip(V,U[l])))/F(U[l][p])
 H=b.copy()
 for k,t in enumerate(V):H[ids[k]]+=t
 if not all(sum(x*(y-z) for x,y,z in zip(r,H,h))==0 for r in M):return None
 return H,len(live)
def exact(a,f):
 if not f.get('rays'):return
 A=f['anchor'];H=f['prefix'];M=matrix(a,A,H)
 for ix,r in enumerate(f['rays']):
  if r['kind']!='weights':continue
  b=r['end']
  fit=repair(M,A[0],b[0],a.j,a)
  if fit is None:continue
  w,n=fit;z=w,A[1]
  try:
   G=a.enc(z,H)
   assert any(x==y==0 and a.j['w'][i][1]==a.j['wscale']for i,(x,y)in enumerate(zip(A[0],w)))
   assert any(A[0][i]-A[0][j]>1<<14 and w[i]-w[j]>1<<14 for group in G.values()for i,j in product(group,repeat=2))
   for k,y in H:
    x=a.at(A,k);t=a.at(z,k)
    assert all(t[l]*x[-1]==x[l]*t[-1]for l in range(3))
   y=a.at(z,r['k']);assert large(y)
   # Individual nonzero contributions that cancel in the same ideal row.
   parts=max(sum(q!=0 and s!=t for q,s,t in zip(m,w,A[0]))for m in M)
   assert parts>1
  except AssertionError:continue
  peak=isqrt(int(sum((F(x*1000*a.t,y[-1]))**2 for x in y[:3])))
  if len(sys.argv)>1:send(a.j,z)
  return dict(index=ix,pivots=n,contributions=parts,changed=sum(x!=t for x,t in zip(A[0],w)),nm=peak,
     address=a.a[r['k']],repair=[[i,hex(t.numerator),hex(t.denominator)]for i,(s,t) in enumerate(zip(b[0],w))if s!=t])
def main():
 X=read('Extra-21');U=read('Public-20');out={};count=Counter()
 for h,d in X.items():
  if len(d)<2:continue
  j=U['jobs'][h];a=Audit(j,U['geo'][j['geom']]);out[h]={}
  for name,r in d.items():
   for q in ['candidates','after']:
    f=r[q];f['prefix']=r['prefix']+([[r['i'],r['received']]]if q=='after'else [])
    ans=exact(a,f);out[h][name+'_'+q]=ans
    if ans:
     count[q]+=1
     print(j['t'],name,q,ans['contributions'],ans['address'],ans['nm'])
 print(count)
 emit('ExactNull-21',out)
if __name__=='__main__':
 if len(sys.argv)>1:sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
 main()
