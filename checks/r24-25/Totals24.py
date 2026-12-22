"""Costs in units of locations, address bits and nm triples. No token model."""
from Grid24 import *
def main():
 R=[];fixed=get('Fixed-24.json');phase=get('Phase-24.json')
 with (P/'Depth-24.csv').open(encoding='utf-8-sig')as f:
  records=list(csv.DictReader(f))
 for t in records:
  M=int(t['tau_nm']);i=int(M==50000);g=F(t['gamma_nm']);contract=t['contract']
  p=int(t['p']);b=int(t['adaptive'])
  fl=14 if g>F(1,10**7)else fixed[i]['min_fixed_at_1e7']
  ul=14 if g>F(1,10**7)else phase[i]['prehistory_lower']
  for dep in [13,14,15,16,p,'any']:
   good=dep in (p,'any')
   no=not good and g<=F(1,10**7) and phase[i]['costs'][str(dep)]['obstruction']
   status='impossible' if no else 'bounded'if good else 'open'
   R.append(dict(tau_nm=M,gamma_nm=g,contract=contract,p=dep,
    adaptive_min_ge=14,adaptive_max_le=b if good else None,fixed_after_free_ge=fl,
    universal_ge=ul,both_fixed_le=131*((1<<p)-1)+14 if good else None,
    bits_used_per_uv_axis=p if good else None,status=status))
 for i,M,g,lo,hi,hr in [(0,5000,5,8,13,14),(1,50000,25,6,13,14),(1,50000,50,3,13,13)]:
  for dep,review in product([16,'any'],[True,False]):
   a=hr if review else hi
   R.append(dict(tau_nm=M,gamma_nm=g,contract='review'if review else'promise',p=dep,
      adaptive_min_ge=lo,adaptive_max_le=a,fixed_after_free_ge=lo,
      universal_ge=lo,both_fixed_le=a,bits_used_per_uv_axis=16,status='inherited'))
 table('Costs-24.csv',R)
 print(len(R),'rows; open means no global proof either way')
if __name__=='__main__':main()
