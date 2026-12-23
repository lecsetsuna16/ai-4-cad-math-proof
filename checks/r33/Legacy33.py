"""Recheck just the R32 distinct geometry and exact noise cut, from its stored attack."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
import json
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
g=F(1,50);h=F(1,1000)
nom=[(F(3,8),F(1,8)),(F(15,8),F(1,8))]
@lru_cache(None)
def rows(p,s):
 out=[]
 for i,j in product([-1,1],repeat=2):
  x,y=p;a=x-1+i*h;v=y+j*h
  d=20+13*v
  out.append((5+s-F(77,20)*a*a+47*a**4*s*(20+10*v)/d,F(57,50)*a**3*(20+12*v)/d))
 return out
def reach(q,s,v,e):
 if q[0]==1:return {5}
 x=[b+a*v for b,a in rows(q,s)]
 return set(range(round(min(x)-e),round(max(x)+e)+1))
def table(s,e):
 V={F(-1),F(1)}
 for p in nom:
  for (b,a),k,m in product(rows(p,s),range(-6,7),[e,-e]):
   t=(k+F(1,2)-b-m)/a
   if abs(t)<1:V.add(t)
 S=sorted(V);V.update((x+y)/2 for x,y in zip(S,S[1:]))
 return {r for v in V for r in product(*(reach(p,s,v,e)for p in nom))}
def main():
 d=json.loads(Path('Sharp32.json').read_text(encoding='utf8'))
 e,t=map(F,d['ties'][0])
 assert e==F(175314286655223476546,1503259650438232421875)
 assert [max(b+a*t for b,a in rows(p,-g))+e for p in nom]==[F(7,2),F(3,2)]
 for k in [F(1,100),F(116622,10**6),e]:
  U,V=table(-g,k),table(g,k)
  assert U&V==({(4,2)}if k==e else set())
 M=list(product([F(i,8)for i in range(1,16)],[F(j,8)for j in range(1,8)]))
 attack=d['attack']['attacks'];assert set(tuple(map(F,r['q']))for r in attack)=={p for p in M if p[0]!=1}
 @lru_cache(None)
 def mask(u,v):
  assert max(abs(u),abs(v))<=1
  return {p:reach(p,-g,u,e)&reach(p,g,v,e) for p in M}
 for A in attack:
  x=tuple(map(F,A['q']));S=set()
  for a,b in A['pairs']:
   m=mask(F(a),F(b))
   assert A['reply']in m[x]
   S.update(p for p in M if m[p])
  assert S==set(M)
 # x=1 has a common nominal first answer 5, so the same second-query coverage applies.
 print('PASS R32 equality, 10 nm, 116.622 nm, ordered pairs',len(M)**2)
if __name__=='__main__':main()
