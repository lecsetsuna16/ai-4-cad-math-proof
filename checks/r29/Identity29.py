"""Read-only exact monitor. No import of the discovery, polynomial, chart or generation libraries.
Local powers expanded by the binomial theorem. Cross products are polynomial identities.
"""
from fractions import Fraction as R
from itertools import product
from math import comb
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json,sys,csv
D=Path(__file__).resolve().parent
def load(file):return json.loads((D/file).read_text(encoding='utf8'))
def vec(r):return tuple(map(R,r))
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
def series(p):return {(i,j):R(x)for i,j,x in p if R(x)}
def add(*polys):
 t=Counter()
 for d in polys:t.update(d)
 return {i:q for i,q in t.items()if q}
unit={(0,0):R(1)}
U={(1,0):R(1)};V={(0,1):R(1)}
def mul(*args):
 d=unit
 for x in args:
  if type(x)!=dict:d={i:y*x for i,y in d.items()if y*x};continue
  t=Counter()
  for (a,b),c in x.items():
   for (i,j),r in d.items():t[a+i,b+j]+=c*r
  d={k:x for k,x in t.items()if x}
 return d
def linear(g,v):return add(*(mul(a,b)for a,b in zip(g,v,strict=True)))
def mono(p):return tuple(max(x[j]for x in list(p)+[(0,0)])for j in range(2))
def local(block):
 if 'power'in block:
  p=list(map(series,block['power']))
  dh=mono(p[0])
  ctrl=[sum(x*R(comb(i,l)*comb(j,m),comb(dh[0],l)*comb(dh[1],m))for(l,m),x in p[0].items()if l<=i and m<=j)
       for i in range(dh[0]+1) for j in range(dh[1]+1)]
  assert min(ctrl)>0 or max(ctrl)<0
  return p
 n,m=block['degree'];k=block['bern'];assert len(k)==(n+1)*(m+1)
 assert min(R(pt[0])for pt in k)>0
 rows=[]
 for x in zip(*k,strict=True):
  r=Counter()
  for t,v in enumerate(x):
   i,j=divmod(t,m+1)
   c=R(v)*comb(n,i)*comb(m,j)
   for l in range(i,n+1):
    for h in range(j,m+1):
     r[l,h]+=c*(-1)**(l-i+h-j)*comb(n-i,l-i)*comb(m-j,h-j)
  rows.append({e:c for e,c in r.items()if c})
 return rows
def affine(s,t):return add(mul(s),mul(t,U))
def registered(block,reg):
 a,b,c,d=vec(block['rect'])
 r=[]
 for i,k in reg:
  k=R(k);assert k>0
  t=(affine(a,b-a),add(mul(c),mul(d-c,V)))[i]
  r.append((mul(t,k),add(unit,mul(t,k-1))))
 assert sorted(i for i,_ in reg)==[0,1]
 return r
def terms(polys,reg):
 d,e=map(max,zip(*(mono(g)for g in polys)))
 ((x,y),(s,t))=reg
 z={(i,j):mul(*([x]*i+[y]*(d-i)+[s]*j+[t]*(e-j)))for i in range(d+1)for j in range(e+1)}
 return [add(*(mul(c,z[i])for i,c in p.items()))for p in polys]
def raw_check(inp,cert,enhanced):
 assert inp['contract']==dict(axes='registered reference in nm; scalar X shift; physical UV',trim='closed ge0',
              budget=[15,34,10000],gamma='1/10000000',limit=5,rounding='nearest-even XYZ nm',
              chart='one physical chart; round only at physical output',free='origin',price=[1,30,12])
 source=set(map(vec,inp['vertices']));center=vec(cert['center'])
 width=vec(cert['width']);dirs=list(map(vec,cert['edges']))
 if enhanced:
  corners=list(product(*[(-z,z)for z in width]))
  assert {tuple(dot(v,t)+c for c,v in zip(center,zip(*dirs))) for t in corners}==source
 else:
  corners=[tuple(v-c for v,c in zip(t,center))for t in source]
  assert dirs==[tuple(i==j for i in range(len(width)))for j in range(len(width))]
 polys=list(map(series,cert['fields']));den,base,*cols=polys
 M=list(map(vec,cert['rank']['W']))
 H=list(map(series,cert['rank']['forms']))
 for col,d in zip(cols,zip(*M),strict=True):assert col==linear(H,d)
 A={tuple(dot(t,x)for t in M)for x in corners}
 assert A==set(map(vec,cert['aux_box']))
 assert cert['rank']['task']==[str(t)for t in M[0]] or vec(cert['rank']['task'])==M[0]
 assert base==mul(den,add(mul(3,U),mul(2,V)))
 total=0;rect=[]
 for p in inp['patches']:
  a,b,c,d=vec(p['rect']);total+=(b-a)*(d-c)
  assert 0<=a<b<=1 and 0<=c<d<=1
  assert all(b<=l or a>=r or d<=s or c>=t for l,r,s,t in rect)
  rect.append((a,b,c,d))
  orig,X,Y,Z,T,F,*G=local(p)
  reg=registered(p,cert['reg'])
  (ux,ud),(vy,vd)=reg
  assert mul(X,ud)==mul(100,orig,ux)and mul(Y,vd)==mul(100,orig,vy)
  assert mul(Z,orig,1000)==mul(X,Y) and mul(400,T)==add(mul(4,Y),mul(-1,X))
  dp,*f=terms(polys,reg)
  raw=[add(F,linear(G,center))]+[linear(G,z)for z in dirs]
  assert all(mul(orig,j)==mul(dp,k)for j,k in zip(f,raw,strict=True))
 return A if total==1 else None
def expected(family,smaller=False):
 if not family:
  den=unit
  terms=[U,add(mul(U,U),mul(U,V),mul(-2,U)),add(V,mul(-1,U))]
  w=R(2,25)if smaller else R(1,10)
  X={(x+2*y+z,y,z)for x,y,z in product((-w,w),(-R(1,100),R(1,100)),(-R(1,10),R(1,10)))}
 else:
  den=add(mul(3),U)
  h=add(mul(den,V),mul(-4,U));Y=mul(U,add(unit,mul(-1,U)))
  terms=[mul(U,den),mul(-2,den,Y),h,add(mul(U,h),mul(R(1,8)if family==1 else 0,den,Y,V,add(unit,mul(-1,V))))]
  w=R(1,500)if smaller else R(1,400)
  v=R(1,400)
  X={(a+b+c+d,a-b+c-d,a+b-c-d,a-b-c+d)for a,b,c,d in product((-w,w),(-v,v),(-v,v),(-v,v))}
 return den,terms,X
def signature_equal(cert,prior,family,smaller):
 # Field equality for every prior vertex, not just an identical rank.
 orig,terms,V0=expected(family,smaller)
 den=series(cert['fields'][0]);cols=list(map(series,cert['rank']['forms']))
 def sig(p):return tuple(sorted(p.items()))
 return {sig(mul(orig,linear(cols,x)))for x in prior}=={sig(mul(den,linear(terms,z)))for z in V0}
def match(study,ans,labels):
 # Do not access answer keys during discovery. The original source identities are
 # introduced only below for independent scoring and certificate reuse tests.
 rows=[];norms={};charts={};families={};gsize={}
 for i,(y,r,(f,k))in enumerate(zip(study,ans,labels,strict=True)):
  pos=k not in ['smaller','broken','wrongtrim','zero','early']
  for mode,x in r.items():
   row=[i,f,k,mode,int(pos),len(json.dumps(y,separators=(',',':')).encode()),x['state']]
   if x['state']=='open':
    rows.append(row+['unproved',x['stage'],x['reason']]);continue
   C=raw_check(y,x,mode=='intrinsic');assert C is not None
   assert signature_equal(x,C,f,k=='smaller')
   flag=signature_equal(x,C,f,False)
   assert flag==pos
   assert x['rank']['minimum_arc_rank']==(3 if f==1 else 2)
   P=x['chart']
   assert R(P['radius'])<R(1,10**7) and R(x['promise_radius'])<R(1,10**7)
   rows.append(row+['equal'if flag else 'different',x['rank']['minimum_arc_rank'],P['budget']])
   if pos and mode=='intrinsic':
    d,t,cc=expected(f)
    assert list(map(series,x['rank']['forms']))==t and d==series(x['fields'][0]) and cc==C
    sig=[x['fields'],x['width'],x['rank'],P,x['promise_radius']]
    assert norms.setdefault(f,sig)==sig
    charts[f]=P;families[f]=i
    gsize[f]=len(json.dumps(x,separators=(',',':')))
 assert len(charts)==3
 return rows,charts,gsize
if __name__=='__main__':
 rows,charts,n=match(*map(load,['Study29.json','Answers29.json','StudyKey29.json']))
 print(Counter((r[3],r[4],r[7])for r in rows))
 print('raw field cross products passed; chart/rank identical within each orbit',n)
 with (D/'Table29.csv').open('w',newline='',encoding='utf8') as fp:
  w=csv.writer(fp);w.writerow(['item','family','change','arm','equivalent','bytes','own_result','comparison','rank_or_stage','queries_or_reason']);w.writerows(rows)
