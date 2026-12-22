"""Small offline packet verifier. Requires trusted, same-source measurements.
It does not read the source, the previously observed pool, the old proof or a label."""
from Reject25 import init
from Pilot24 import *
def certify(T,rows,vstar):
 assert len(rows)==2 and rows[0][0]==rows[1][0]
 for i,j,r in rows:
  assert all(type(t)==int and 0<t<N for t in (i,j))
  assert len(r)==3 and all(type(z)==int and -2**27<=z<2**27 for z in r)
 assert type(vstar)==int and 0<vstar<N
 q=[uv(row[:2]) for row in rows]
 t=uv((rows[0][0],vstar))
 k=[T.c.k(x[1])for x in q]
 l=mm([T.c.k(t[1])],inv(k))[0]
 w=T.c.w(T.W,*t)
 coeff=[a*T.c.w(T.W,*p)/w for a,p in zip(l,q)]
 # Extra check in the full 14-term cardinal coordinates, at the same u.
 assert mm([coeff],[T.leverage(p)for p in q])[0]==T.leverage(t)
 f=T.pred(t);d=sum(map(abs,coeff))/2
 pts=[T.pred(x)for x in q]
 y=[f[j]+sum(a*(r[-1][j]-b[j]) for a,r,b in zip(coeff,rows,pts))for j in range(3)]
 lower=sum(max(0,abs(z)-d)**2 for z in y)
 return lower
def sqrt9(x):return F(isqrt(int(x*10**18)),10**9)
def main():
 for pkt in get('Pair-25.json'):
  M=pkt['tau'];lo=certify(init(M),pkt['rows'],pkt['evaluate_v'])
  assert lo>M*M
  print(M,'two rows suffice, E >=',float(sqrt9(lo)),'nm')
if __name__=='__main__':main()
