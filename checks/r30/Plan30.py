"""Derive the locked-family policy from legal public fields, before the actual centre and weight.
D=measured physical address, J=privileged closed-domain membership. No qualification inferred from a missing bit.
"""
from Gates30 import *
from collections import Counter
def codes(c,w,K,L,q):
 x,y=q
 if not legal(x,y,c,L):return 'OUT'
 side=int(x>=1)
 return round(dis(B(x-side,y),K[side],w))
def dyad_ok(q):return q.denominator&(q.denominator-1)==0
def shell_policy(K=[F(24),F(20)]):
 g=compile_cuts(K);a,b=g['cuts'];tc,ts=g['thresholds']
 boxes=[(O,a,O,b),(a,A,O,b),(O,A,b,H),(O,A,H,A),(A,F(2),O,A)]
 L=[F(1,16)]*3
 def menu(c,w,p):
  N=1<<p;valid=[]
  for index,box in enumerate(boxes):
   for i,j in product(range(1,N),repeat=2):
    x,y=local(box,(F(i,N),F(j,N)))
    if not legal(x,y,c,L):continue
    side=int(x>=1);V=dis(B(x-side,y),K[side],w)
    if V.denominator==2 and V.numerator%4==1:valid.append([index,i,j,x,y,V])
  return valid
 table=[[menu(c,t,p)for p in (1,2,3)]for c,t in ((H,tc),(F(3,8),ts))]
 assert not table[1][0] and not table[1][1] and table[1][2]
 # Candidate-centre trusted query is a physical address. It may be on a boundary.
 e,r,s=g['J'];j0=(F(r,2**e),F(s,2**e))
 assert legal(*j0,H,L)and not legal(*j0,F(3,8),L)
 Q=[tuple(g['center'][4:6]),tuple(g['physical'])]
 # Same 3-bit index menu. Inverse register handles reversals.
 assert Q[0]==tuple(table[0][0][0][3:5])and Q[1]in [tuple(t[3:5])for t in table[1][2]]
 for h,(p,w)in enumerate(zip(Q,(tc,ts))):
  half=dis(B(*p),K[0],w)
  assert half.denominator==2 and round(half)<half
  for c in (H,F(3,8)):assert legal(*p,c,L)
 # A dyadic physical grid can never hit a tie at ts on either support.
 assert all_nondyadic(obstruction(ts,K))
 return dict(plan=g,full_table=table,J=j0,query=Q,thresholds=[tc,ts],K=K)
def play(plan,askJ,read):
 which=0 if askJ(*plan['J']) else 1
 q=plan['query'][which];response=read(*q)
 t=plan['thresholds'][which];m=dis(B(*q),plan['K'][0],t)
 assert response!='OUT'and m.denominator==2 and m.numerator%4==1
 return ('pass' if response<m else 'reject'),q,response
def main():
 p=shell_policy();K=p['K'];mc,ms=p['thresholds'];L=[F(1,16)]*3
 path=[]
 for c,t in [(H,mc),(F(3,8),ms)]:
  for w in [F(4,5),t-F(1,10**9),t,t+F(1,10**9),F(19,20),F(8,5)]:
   label,Q,answer=play(p,lambda x,y:legal(x,y,c,L),lambda x,y:codes(c,w,K,L,(x,y)))
   T=max(dis(q,k,w)for q,k in zip((peak(c),R),K))
   assert (label=='pass')==(T<=5)
   path.append(dict(c=c,w=w,J=legal(*p['J'],c,L),Q=Q,r=answer,label=label,truth=T))
 # Optional richer interface: OUT is a truthful answer, not a missing token.
 # Recheck four supplied discrete sources separately.
 z=[]
 for c,w in product((H,F(3,8)),(A,F(5,4))):
  z.append(codes(c,w,K,L,(F(7,32),F(33,64))))
 assert z==[4,5,'OUT','OUT']
 p['routes']=path;p['given_four']=z
 # exact dyadic counter-pair for any fixed old finite p
 collisions=[]
 for b in [3,5,7]:
  pool=[];caps=[]
  for i in range(2*(2**b)+1):
   for j in range(2**b+1):
    x,y=F(i,2**b),F(j,2**b)
    if not legal(x,y,F(3,8),L):continue
    side=int(x>=1);q=B(x-side,y)
    if not q:continue
    pool.append((x,y));u=codes(F(3,8),ms,K,L,(x,y))
    bound=limit(q,K[side],F(2*u+1,2))
    assert bound>ms
    caps.append(bound)
  next_w=(ms+min(min(caps),F(8,5)))/2
  assert all(codes(F(3,8),ms,K,L,q)==codes(F(3,8),next_w,K,L,q)for q in pool)
  assert dis(peak(F(3,8)),24,ms)==5<dis(peak(F(3,8)),24,next_w)
  collisions.append([b,len(pool),ms,next_w,dis(peak(F(3,8)),24,next_w)])
 p['collisions']=collisions
 dump('Menu30.json',p)
 print('PASS',len(path),'paths',[[len(l)for l in a]for a in p['full_table']],p['J'],p['query'],collisions)
if __name__=='__main__':main()
