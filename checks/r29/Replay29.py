"""Offline checks. Policy sees only a certified public plan and paid integer replies.
The service evaluates unmodified source coefficients, including rational Bezier patches.
"""
from Identity29 import *
from Pair29 import compare
from Chart28 import convert,address
from Policy28 import probe
from itertools import combinations
def det(rows):
 if len(rows)==1:return rows[0][0]
 return sum((-1)**j*v*det([t[:j]+t[j+1:]for t in rows[1:]])for j,v in enumerate(rows[0])if v)
from math import lcm
G=R(1,10000000)
def measure(y,cert,i,j,P):
 x=address(P,i,j)
 t=[None,None]
 for a,(k,s)in zip(x,cert['reg']):
  s=R(s);t[k]=a/(s+(1-s)*a)
 z=[]
 for patch in y['patches']:
  l,r,b,h=vec(patch['rect'])
  if not(l<=t[0]<=r and b<=t[1]<=h):continue
  u,v=(t[0]-l)/(r-l),(t[1]-b)/(h-b)
  if 'power'in patch:
   raw=[sum(R(q)*u**a*v**c for a,c,q in p)for p in patch['power']]
  else:
   n,m=patch['degree']
   vals=[comb(n,i)*u**i*(1-u)**(n-i)*comb(m,j)*v**j*(1-v)**(m-j)for i in range(n+1)for j in range(m+1)]
   raw=[dot(vals,vec(p))for p in zip(*patch['bern'])]
  d,X,Y,Z,g,f,*A=raw
  assert d and g/d>=0 and [X/d,Y/d,Z/d]==[100*x[0],100*x[1],10*x[0]*x[1]]
  z.append((f/d,tuple(q/d for q in A)))
 assert len(set(z))==1
 return z[0],x,t
def check_packet(c,receipt):
 # Independent elimination using actual field rows, in the recovered joint cube.
 W=vec(c['width']);a=vec(c['center']);B=list(map(vec,c['edges']))
 d=len(W);constraints=[]
 def add(v,k):
  L=lcm(k.denominator,*[a.denominator for a in v])
  constraints.append(([int(a*L)for a in v],int(k*L)))
 for j,k in enumerate(W):
  v=[R(i==j)for i in range(d)]
  add(v,k);add([-x for x in v],k)
 for (bias,f),r in receipt:
  b=bias+dot(a,f);v=[dot(e,f)for e in B]
  for s in [-1,1]:
   h=R(1,2)+s*(r[0]-b)
   if h<dot(list(map(abs,v)),W):add([s*x for x in v],h)
 values=[]
 for group in combinations(constraints,d):
  A,b=zip(*group);q=det(A)
  if not q:continue
  v=[det([line[:j]+[h]+line[j+1:]for line,h in group])for j in range(d)]
  if q<0:v=[-t for t in v];q=-q
  if all(dot(row,v)<=h*q for row,h in constraints):values.append(R(sum(v),q))
 return min(values),max(values)
def routine(inp,c,e):
 w=vec(c['width']);a=vec(c['center']);B=list(map(vec,c['edges']))
 # Projected task row is (1,...,1). These are material source instances, never selector inputs.
 coord=[e*t/sum(w)for t in w];assert all(abs(u)<=v for u,v in zip(coord,w))
 src=[t+dot(row,coord) for t,row in zip(a,zip(*B))]
 P=convert(c['chart']);cache={};fields=[]
 def read(i,j):
  (b,f),actual,native=measure(inp,c,i,j,P)
  raw=b+dot(f,src);r=[round(raw),0,0]
  cache[i,j]=((b,f),r)
  fields.append([actual,native,raw])
  return r
 verdict,log,short=probe(P,read)
 lo,hi=check_packet(c,[cache[i,j]for i,j,_ in short])
 assert lo<=e<=hi
 assert (verdict=='fail'and lo>0 or verdict=='pass'and hi<=0 or verdict=='review'and -G<lo<=hi<G)
 return dict(raw_source=src,e=e,verdict=verdict,interval=[lo,hi],path=log,short=short,fields=fields)
def main():
 data=load('Study29.json');keys=load('StudyKey29.json');answers=[a['intrinsic']for a in load('Answers29.json')]
 refs=load('old/Plans-28.json')
 route={};proof=[];summ=Counter();pairs=[]
 for i,(y,c,(f,k)) in enumerate(zip(data,answers,keys)):
  source=next(j for j,t in enumerate(keys)if t==[f,'columns'])
  result=compare(data[source],y,answers[source],c)
  pairs.append([source,i,result])
  if k in ['early','wrongtrim','broken','zero']:assert result['result']=='unproved';continue
  if k=='smaller':assert result['result']=='different';continue
  assert result['result']=='equal'and result['same_chart']
  # Compare against the OLD plan only after the frozen cold run.
  assert c['chart']==refs[('B','C1','C2')[f]]['winner']
  for e in (-G,0,G):
   rec=routine(y,c,e)
   common=(rec['path'],rec['interval'],rec['verdict'])
   assert route.setdefault((f,e),common)==common
   summ[rec['verdict']]+=1;summ['calls']+=len(rec['path'])
   if k=='all':proof.append(dict(i=i,**rec))
 print('PASS raw-response replay',summ,'cold plan equals old in 30 cases, 9 representative paths')
 for file,data in [('Replays29.json',proof),('Pairs29.json',pairs)]:
  (D/file).write_text(json.dumps(data,default=str,separators=(',',':')),encoding='utf8')
if __name__=='__main__':main()
