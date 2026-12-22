"""Compare two visible inputs without a family name. No generator, key or old graph."""
from Identity29 import raw_check,series,vec,linear,add,mul
from Cold29 import cold
from fractions import Fraction as R
from pathlib import Path
import json,sys
def compare(A,B,X=None,Y=None):
 X=cold(A)if X==None else X
 Y=cold(B)if Y==None else Y
 if X['state']!='proved'or Y['state']!='proved':
  return {'result':'unproved','obstructions':[t.get('reason')for t in (X,Y)]}
 fields=[list(map(series,c['fields']))for c in [X,Y]]
 def vertices(raw,cert,den):
  S=raw_check(raw,cert,True)
  assert S
  d,b,*k=map(series,cert['fields'])
  forms=list(map(series,cert['rank']['forms']))
  return {tuple(sorted(mul(den,add(b,linear(forms,a))).items())):a for a in S}
 L=vertices(A,X,fields[1][0]);M=vertices(B,Y,fields[0][0])
 if L.keys()==M.keys():
  return dict(result='equal',same_chart=X['chart']==Y['chart'],
     vertex_map=[[L[k],M[k]]for k in sorted(L)],count=len(L))
 # A separating functional suffices even without relying on irredundancy.
 for k in sorted({t for P in (L,M)for f in P for t,c in f}):
  for sign in [1,-1]:
   witness=[]
   for P in [L,M]:
    value,f=max((sign*dict(j).get(k,0),j) for j in P)
    witness.append([value,P[f]])
   if witness[0][0]!=witness[1][0]:
    return dict(result='different',common_numerator_monomial=k,sign=sign,extrema=witness)
 return dict(result='different_vertices',scope='injective parallelotope only')
if __name__=='__main__':
 args=sys.argv[1:]
 if len(args)==2:rows=[json.loads(Path(n).read_text(encoding='utf8'))for n in args]
 else:
  assert len(args)==3
  L=json.loads(Path(args[0]).read_text(encoding='utf8'))
  rows=[L[int(n)]for n in args[1:]]
 print(json.dumps(compare(*rows),default=str))
