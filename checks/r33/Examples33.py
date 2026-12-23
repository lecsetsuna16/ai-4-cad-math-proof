"""Exact development examples. Code 0 has BOTH bin endpoints included."""
from fractions import Fraction as F
import itertools,json
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
def triple(s,u,v):return 2+s+u,2+s-u+v+u*v/32,2+s-v
def strip(s,u,v):return 8*(s+2*u+v),8*(s*s-u-2*v)
def bad(s,u,v):return 8*(s+u),8*(s+v),8*(2*s*s+u+v)
def main():
 g=F(3,5);m=F(5,4)
 b=3*(F(1,2)+F(1,20))+m*m/32
 assert b==F(4349,2560)<3*g
 claims=[]
 for s in [-g,g]:
  k=2*s/(1-s/32)
  for (i,j),(u,v) in zip(itertools.combinations(range(3),2),[(-s,-k),(-s,s),(k,s)]):
   w=triple(s,u,v)
   assert max(abs(u),abs(v))<=m and w[i]==w[j]==2
   claims.append((s,u,v,w))
 # For 0<=s<=1 the exact algebraic inequalities are proved separately; evaluate rational probes.
 for s in [F(i,100)for i in range(101)]:
  r=s*(1-s);d=-min(F(1,32),r/3)
  u=-(s+s*s-d)/2;v=d-u
  assert abs(u+v)<=F(1,32) and max(abs(u),abs(v))<=1
  assert (tuple(map(round,strip(s,u,v)))==(0,0))==(r<=F(7,32))
  h=s-2*s*s
  for (i,j),(u,v) in zip(itertools.combinations(range(3),2),[(-s,-s),(-s,h),(h,-s)]):
   w=bad(s,u,v);assert w[i]==w[j]==0 and max(abs(u),abs(v))<=1
  a=min(r,F(1,16));w=bad(s,a-s,a-s)
  assert (tuple(map(round,w))==(0,0,0))==(r<=F(3,32))
 assert 8*(F(1,4)-F(3,32))==F(5,4)
 # One-coordinate no skips need not imply no skips along a simultaneous diagonal.
 f=lambda u,v:int(u>=F(1,2))+int(v>=F(1,2))
 assert f(0,0)==0 and f(1,1)==2 and f(1,0)==1
 # Integer monotonicity alone cannot justify interpolating the original raw values.
 assert round(F(21,10))==round(F(41,20))==round(F(2))==2 and F(41,20)<F(21,10)
 # A second direct comparison with BGV quasi-affinity on the open unit cube.
 P=lambda s,u,v:(s,s+u+v,s-u*u-v)
 assert P(F(1,2),F(1,4),F(3,4))==P(F(1,2),F(3,4),F(1,4))
 Path('Examples33.json').write_text(json.dumps(dict(sum_bound=b,pairs=claims,strip_r='7/32',triple_r='3/32'),indent=1,default=str),encoding='utf8')
 print('PASS exact witnesses + 101 rational regression values')
if __name__=='__main__':main()
