"""Tabulate the range uniform in all realizable free histories.
A missing upper certificate is recorded as open, not as infinite cost."""
from Cases22 import readj,csvout,F
def main():
 table=readj('Plan-23.json');A=readj('Cubes-23.json');out=[]
 for m,glist in [(5000,['1/10000000','1/4','5']),(50000,['1/10000000','1/4','25','50'])]:
  b=[c['summary'] for c in A if c['summary']['tau_nm']==m]
  q=table[str(m)]
  for g in glist:
   L=max(x['dimension'] for x in b if F(x['gamma_nm'])>=F(g))
   for contract in ('promise','review'):
    W=F(g)*(2 if contract=='promise' else 1)
    for kind in ('ideal','rounded'):
     for address in ('continuous','grid65536'):
      z=sorted((len(a['points']),F(a[kind]),k)for k,a in q.items()if isinstance(a,dict) and F(a[kind])<W)
      if z:n,d,plan=z[0]
      else:n=d=plan=None
      assert n is None or L<=n
      out.append(dict(tau_nm=m,gamma_nm=g,contract=contract,address=address,receipt=kind,lower_adaptive=L,upper_universal=n,
           gap=n-L if n is not None else None,status='closed'if n==L else'interval'if n else'upper-open',
           sufficient_plan=plan,diameter_upper_nm=float(d)if d is not None else None))
 csvout('Bounds-23.csv',out)
 print('PASS',len(out),'bounds,',sum(x['status']=='closed'for x in out),'closed')
if __name__=='__main__':main()
