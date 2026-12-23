"""Small interface examples and independent checks. No geometry or response ranking oracle."""
from Audit32 import *
from Replay32 import verify_pair
def unit():
 # two measurements on same s,t. s<=-.6 gives sum<4 and s>=.6 gives sum>4.
 assert 2*(H+F(1,20))<2*F(3,5)
 P=[]
 for q in [-1,1]:
  r=[]
  for s in [-F(3,5),F(3,5)]:
   t=-s*q
   assert abs(t)<=F(4,5) and 2+s+q*t==2
   r.append((s,t))
  P.append(r)
 assert not set(P[0])&set(P[1])
 # local codes (2,2), not jointly available with one common bias
 assert round0(F(7,5)+F(1,5))==round0(F(13,5)-F(1,5))==2
 assert F(3,2)-F(7,5)>F(5,2)-F(13,5)
 return P
def joint(d):
 # Optional extra inverse trim. The smaller shell is x<=7/8. All Z on it are identical.
 # Evaluate a universal bound at distance 1/8 from the crest.
 m=d['limit'];delta=F(1,8)
 upper=5+m-d['D']*delta**2+d['A']*m*delta**4+d['T']*delta**3
 assert max(d['g'],d['h'])<=d['q'] and upper<=5-d['gamma']
 # Exact high crest and a single-sided false negative at the trim.
 assert 5+d['gamma']>5 and legal(d,F(7,8),F(1,4))
 return dict(full_peak=5+d['gamma'],small_upper=upper,theta=[d['gamma'],Z],edge=[F(7,8),F(1,4)])
def main():
 d=read('Dev32.json')[0];checkmodel(d)
 pair=read('Results32.json')[0]['xy'];a,b=pair
 # Preflight: no truth is used. Existence of one source for the whole visible prefix.
 out=dict(unit=unit(),one_sided=joint(d))
 out['preflight']=[]
 for hist in [[],[(a,3)],[(a,3),(b,1)],[(a,4),(b,3)],[(a,0)]]:
  r=status(d,hist);out['preflight'].append([hist,r]);print('history',hist,'feasible',list(r))
 assert [set(x)for h,x in out['preflight']]==[{0,3},{0,3},{0},{3},set()]
 t=read('Trade32.json');out['price_lower']=ladder(dict(d,rho_um=t['blocked_rho']),t['attack'],True)
 assert t['blocked_rho']==1+max(k['rho'][0]for k in t['plans'])
 for v in t['plans']:
  verify_pair(d,v['xy'],v['eta_pm'])
  for r,e in zip(v['rho'],[10,50,100]):
   c=dict(d,rho_um=r,eta_nm=e)
   assert all(legal(c,*p)for p in v['xy'])
   verify_pair(c,v['xy'],1000*e)
   f=dict(c,rho_um=r+1)
   assert not all(legal(f,*p)for p in v['xy']) or any(
    len(status(f,list(zip(v['xy'],p))))==2 for p in product(range(-3,7),repeat=2))
 # Independent box feasibility and code check of each actually selected mirror site.
 for row in read('Orders32.json'):
  z=dict(d,rho_um=row['rho'])
  for q in set(tuple(q) for l in row['attempts'].values()for q in l):
   assert legal(z,*q)
   assess=[q,b];verify_pair(z,assess,10000)
 print('PASS limits',out['one_sided'],out['price_lower'])
 write('Interface32.json',out)
if __name__=='__main__':main()
