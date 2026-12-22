"""Lift two-band residuals all the way back to the presented raw-control prior."""
from Policy28 import *
def lift(E,W,a):
 v=[dot(a,t)for t in zip(*W)]
 m=len(E[0]);A,p=rref([row+[d]for row,d in zip(E,v)],m)
 assert len(p)==len(E)
 b=[F(0)]*m
 for i,j in enumerate(p):b[j]=A[i][-1]
 assert [dot(x,b)for x in E]==v
 return b
def main():
 cases=get('Study29.json');data=convert(get('Answers29.json'));orig=get('StudyKey29.json')
 L=convert(get('old/AddressAudit-28.json'))
 out=[]
 for i,(family,k)in enumerate(orig):
  if k in ['smaller','zero','broken','wrongtrim','early']:continue
  c=data[i]['intrinsic'];P=c['chart'];J=L[family+1]
  E=c['edges'];W=c['rank']['W'];T=c['aux_box']
  H=[[F(z)-v for z,v in zip(p,c['center'])]for p in cases[i]['vertices']]
  def verify(a):
   b=lift(E,W,a)
   z=sorted(dot(b,x)for x in H)
   assert z==sorted(dot(a,x)for x in T)
   return z[-1],b
  basis=eye(len(E));Z=[verify(a)[1]for a in basis]
  mask=[0,0]+[row[1]for row in P['common'][:len(W)-2]]
  assert 1+verify(mask)[0]==P['lambda_max']and 1-verify([-z for z in mask])[0]==P['lambda_min']
  t=[0,1]+[-row[0]for row in P['common'][:len(W)-2]]
  assert max(abs(dot(t,v))/(1+dot(mask,v))for v in T)==P['Y']
  errors=[]
  for j,b in enumerate(P['bands']):
   pos=[0,b['C']*P['K']//2,b['C']*P['K']]
   if family==1:pos.append(J['loose_support_same_lambda'][j][0])
   for a in pos:
    A=index(P,j,a);uv=address(P,*A);m=mval(P,j,a)
    _,N,*f=[val(read(q),*uv)for q in c['rank']['forms']]
    p=[-r/N-c0-c1*m for r,(c0,c1)in zip(f,P['common'])]
    h,_=verify([0,0]+p)
    raw=(abs((3*uv[0]+2*uv[1]-b['t'])*val(read(c['fields'][0]),*uv)/(-N)-m))
    assert (raw+h)/P['lambda_min']<=J['eps'][j]
    errors.append(dict(slot=[j,a],support=h,old_independent=sum(abs(x)for x in p)*F(1,100)if family==1 else None))
  if family==1:
   assert sum(v[1]for v in J['loose_support_same_lambda'])>P['guard']>sum(J['eps'])
  out.append(dict(i=i,raw_dual=Z,support=errors))
 dump('Support29.json',out)
 print('raw lifts',len(out),'all transported vertex lists, directions checked',sum(len(x['support'])for x in out))
if __name__=='__main__':main()
