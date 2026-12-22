"""Offline only. Re-encode public N test pieces, verify exact source replies,
and try a new simultaneous cancellation after the support-aware question."""
from Select20 import *
from Exact20 import *
import sys
from itertools import combinations
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root))
from weightaudit.review import BASE,load_input
from weightaudit.review_math import signature,project,pieces
from vectorcad.reader import net_at
from triminfo.check import sender
from tieproof.verify import norm,valid
from blindfield.check import record
from math import isqrt
def enclose(n):
 a=isqrt(n.numerator*10**12//n.denominator)
 return [a,a+int(F(a*a,10**12)!=n)]
def kernel(j,g,old,extra,P,W):
 # Search uses a floating ranking only. Redo chosen 3x3 solves in Q.
 used=set().union(*(coeff(g,a).keys()for a,y,*_ in old))
 B=coeff(g,extra);v=at(P,W,B)
 V=np.array(P,float);w=np.array(W,float)
 lo,mid,hi=np.asarray(j['w'],float).T/j['wscale']
 I=[i for i in B if i not in used and lo[i]<w[i]<hi[i]<1]
 rows={i:[a*B[i]for a in minus(P[i],v)]for i in I}
 slack=np.minimum(w-lo,hi-w)
 M=np.array([[float(x)*slack[i]for x in rows[i]]for i in I])
 piv=[]
 for _ in range(3):
  score=np.sum(M*M,axis=1);p=score.argmax();piv.append(I[p])
  d=M[p]/np.linalg.norm(M[p]);M=M-np.outer(M@d,d)
 assert len(set(piv))==3
 grid=phi(g,len(P));Q,d=decoded(j)
 model=(grid*np.array(d,float))@np.array(Q,float)/(grid@np.array(d,float))[:,None]
 R=[[rows[i][k]for i in piv]for k in range(3)]
 best=None
 for j0 in I:
  if j0 in piv:continue
  m=solve(R,[-x for x in rows[j0]])
  for sign in (1,-1):
   z={i:sign*t for i,t in zip(piv+[j0],m+[F(1)])}
   t=min((F(j['w'][i][2 if r>0 else 0],j['wscale'])-W[i])/r for i,r in z.items()if r)
   if t<=0:continue
   A=W.copy()
   for i,r in z.items():A[i]+=r*t*F(999,1000)
   w1=np.array(A,float)
   X=(grid*w1)@V/(grid@w1)[:,None]
   s=np.linalg.norm(X-model,axis=1)
   if best is None or s.max()>best[0]:best=s.max(),A,g['addresses'][int(s.argmax())]
 assert best
 return best[1],best[2]
def main():
 U=load();R=load('Receipts');I=load('Invoice')
 panel=json.loads((BASE/'panel.json').read_text(encoding='utf8'))
 ref=Path(sys.argv[2])/'Review19-witness.json'
 seeds={a['packet']:a for a in json.loads(ref.read_text(encoding='utf8'))['found']}
 proof={}
 for i in [0,14]:
  _,A,src,M=load_input(i,panel)
  P=[project(p)for row in A['H']for p in row];W=norm(A)
  for h,tr in R.items():
   j=U['jobs'][h];t=j['t'];b=j['b']
   if not((i==14 and h in seeds)or (i==0 and I['jobs'][h]['face']=='N01' and (t,b)==(5,8))):continue
   g=U['geo'][j['geom']]
   Q,wire=sender(A,t,'B',b)
   assert signature([*wire,g['T']])==h and valid('D',W,norm(Q))==bool(j['D'])
   code=pieces(Q)
   def build(X,L,old,query):
    assert min(L)>0 and max(L)==1
    assert valid('D',L,norm(Q))==bool(j['D'])
    other=net_at(A,X,L)
    back,packet=sender(other,t,'B',b)
    assert norm(other)==L and signature(back)==signature(Q)and signature([*packet,g['T']])==h
    assert [project(p)for row in other['H']for p in row]==list(map(tuple,X))
    ps=pieces(other)
    for a,r,*_ in old:
     m,_=record(ps,code,M,a);o,_=record(src,code,M,a)
     assert m['reply']==r==o['reply']
     if i==14:assert m['source']==o['source']
    y,E=record(ps,code,M,query)
    O,e=record(src,code,M,query)
    assert e<=F(t,1000)**2<E
    return dict(at=query,first=enclose(e),second=enclose(E),reply=y['reply'],source=signature(other))
   D=dict(face=i+1,w=list(map(str,W)),xyz=[list(map(str,p))for p in P])
   old=tr['A']['path'];new=tr['C']['path']
   if i==14:
    s=seeds[h];assert len(old)==4 and [x[:2]for x in old]==s['common']
    k=s['index'];assert W[k]==F(s['w0'])
    L=W.copy();L[k]=F(s['w1'])
    a=s['address']
    D['original']=build(P,L,old,a)
    assert D['original']['source']==s['alt']
    D.update(index=k,alt=str(L[k]))
    q,y,why=tr['extra']
    assert q==new[2][0] and why=='support'
    action,_=record(pieces(net_at(A,P,L)),code,M,q)
    assert action['reply']!=y and record(src,code,M,q)[0]['reply']==y
    D['contrast']=[q,y,action['reply']]
    H,u=kernel(j,g,old,q,P,W)
    D['cancel']=build(P,H,old+new+[tr['extra']],u)
    D['changed']={k:str(x)for k,x in enumerate(H)if x!=W[k]}
    print('N15',t,b,D['original'],D['contrast'],D['cancel'],list(D['changed']))
   else:
    D['delete']=[]
    for a,q in [(new[0],new[1]),(new[1],new[0])]:
     x,w=deletion(j,g,a,q)
     D['delete'].append(build(x,w,[a],q[0]))
    D['delete_old']=[]
    for a,q in [(old[0],new[1]),(old[1],new[0])]:
     x,w=deletion(j,g,a,q)
     D['delete_old'].append(build(x,w,[a],q[0]))
    D['same_spot']=[build(*common_spot(j,g,r),[r],[44120,32766])for r in old[:2]]
    print('N01 same spot',D['same_spot'])
   proof[h]=D
 assert len(proof)==3
 dump('Witness',proof)
if __name__=='__main__':main()
