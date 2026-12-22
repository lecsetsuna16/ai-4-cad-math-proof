"""Receiver of a separating certificate, no access to source or historical trace.
A receipt is assumed authentic (same source) as in the experiment. Fixed normalised true weights.
Packet: measured rows, one dyadic evaluation site, three ordered lists of row indices.
"""
from Pilot24 import *
if not __debug__:raise RuntimeError('Run with assertions enabled')
den=10**32
def dec(x):return F(round(den*x),den)
def init(m):
 D=load('Free-25.json.gz')[str(m)]
 W=list(map(F,D['W']));H=[list(map(F,r))for r in D['old']]
 c=Frame(m).norm()
 assert len(W)==133 and all(lo<=w<=hi for w,lo,hi in zip(W,c.lo,c.hi))
 return Pilot(c,W,H,[[F(0)]*3 for j in range(14)])
def lower(P0,J):
 m=P0.c.M
 v=tuple(F(a,1<<32) for a in J['eval32'])
 assert len(v)==2 and all(0<t<1 for t in v)
 ys={}
 for i,j,z in J['rows']:
  assert 0<i<N and 0<j<N and len(z)==3 and all(type(a)==int and -2**27<=a<2**27 for a in z)
  ys[uv((i,j))]=z
 assert len(ys)==len(J['rows'])<=42
 Q=list(ys)
 a=[[dec(q)for q in P0.leverage(x)]for x in Q]
 b=[dec(q)for q in P0.leverage(v)]
 val=[]
 for h,sel in enumerate(J['basis']):
  assert len(sel)==14==len(set(sel)) and min(sel)>=0 and max(sel)<len(Q)
  lam=[u for u, in solve(list(zip(*(a[j]for j in sel))),[[t] for t in b])]
  assert [dot(lam,vv)for vv in zip(*(a[j]for j in sel))]==b
  total=sum(map(abs,lam))
  y=dec(P0.pred(v)[h])+dot(lam,[ys[Q[j]][h]-dec(P0.pred(Q[j])[h]) for j in sel])
  err=half*total+(1+total)*(1+14*102000000)/den
  val.append(max(0,abs(y)-err))
 assert len(val)==3 and dot(val,val)>m*m
 return F(isqrt(int(dot(val,val)*10**18)),10**9)
def main():
 for J in get('Reject-25.json'):
  q=lower(init(J['tau']),J)
  print('FAIL certified',J['tau'],'nm',len(J['rows']),'retained, E >=',float(q),'nm')
if __name__=='__main__':main()
