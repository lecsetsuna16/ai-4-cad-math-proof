"""Read a constrained oriented B-rep, recover analytic families, and certify the glue.
No access to generator names, visible fixture keys, or evaluated truth."""
from Exact30 import *
from collections import Counter,defaultdict
from functools import lru_cache
import sys
@lru_cache(None)
def basis(p,x,y):
 a,b=invert(p,(x,y));return [r*s for r,s in product(bern(4,a),bern(3,b))]
def layer(poly,x,y,p):
 c=basis(tuple(p),x,y)
 return tuple(sum((s*r for s,r in zip(c,t)),O) for t in zip(*poly))
def gkey(f):
 # 5 x 4 nodes distinguish polynomials on the entire registration plane.
 # Dividing the entire family by one positive scale, not each vertex independently.
 n=f['net'];w=f['register'];x0,x1,y0,y1=w
 need((x1-x0)*(y1-y0)>0,'orientation')
 need(n and all(len(t)==20 and all(len(z)==5 and z[0]>0 for z in t)for t in n),'positive net')
 z=[layer(r,O,O,w)[0]for r in n]
 need(min(z)>0 and len(set(z))==1,'nonconstant homogeneous gauge')
 return tuple(tuple(tuple(v/z[0]for v in layer(t,F(i,2),F(j,3),w))for i,j in product(range(5),range(4)))for t in n)
def fit(key,xlo,xhi):
 need(xhi==xlo+1 and xlo in (0,1),'support extent')
 h=[];k=[];weights=[]
 for g in key:
  mid=F(xlo)+H
  # The y=1/3 value is an interior rational recovery address in the POLYNOMIAL,
  # not a free reading on a source.
  idx=int(2*mid)*4+1
  d,x,y,ref,delta=g[idx];q=B(H,F(1,3))
  w=1+(d-1)/q
  need(w>0 and d>0,'weight')
  h.append(4*ref/d);k.append(delta/(w*q));weights.append(w)
  for (i,j),row in zip(product(range(5),range(4)),g):
   x=F(i,2);y=F(j,3);z=x-xlo;q=B(z,y);D0=1+(w-1)*q
   need(row==(D0,100000*x*D0,100000*y*D0,h[-1]*z*z*D0,k[-1]*w*q),'unsupported homogeneous field')
 need(len(set(k))==len(set(h))==1 and k[0]>5,'support variation')
 need(not xlo and h[0]==0 or xlo and h[0]>0,'two supports')
 return (h[0],k[0],tuple(weights))
def edge_formula(p,group,descriptor):
 # Exact restriction to a conic or a line. All symbolic degrees are small.
 x,y,d=map(tuple,p);t=minus(x,times(group,d))
 r=times(4,t,minus(d,t),y,minus(d,y));D4=times(d,d,d,d)
 alpha,K,ws=descriptor
 for w in ws:
  h=plus(D4,times(w-1,r))
  yield (times(100000,x,d,h),times(100000,y,d,h),
         plus(times(alpha,t,t,h),times(K*w,r,d,d)),times(d,d,h))
def common_edges(o):
 # Every edge has one increasing parameter. A use of sign -1 traverses backwards.
 v=list(map(tuple,o['vertices']));edges=o['edges'];faces=o['faces']
 need(len(set(v))==len(v),'duplicated vertex')
 refs=defaultdict(list);rings=[];seen=set()
 for j,face in enumerate(faces):
  x0,x1,y0,y1=face['register'];paths=[]
  for loop in face['loops']:
   visits=[]
   for tag,sgn,crv in loop:
    need(sgn in (1,-1),'coedge sign')
    refs[tag].append((j,sgn))
    edge=edges[tag];p=edge['plane'];a,b=edge['ends'];seen.update((a,b))
    need(0<=a<len(v)and 0<=b<len(v)and a!=b,'edge vertices')
    need((endpoint(p,0),endpoint(p,1))==(v[a],v[b]),'endpoint')
    need(len(crv)==3 and crv[2]==p[2],'pcurve gauge')
    for z,q,l,h in zip(p[:2],crv[:2],[x0,y0],[x1,y1]):
     need(plus(times(h-l,q),times(l,crv[2]))==tuple(z),'pcurve mismatch')
    visits.append((a,b)if sgn>0 else(b,a))
   need(len(visits)>=3 and len(set(a for a,b in visits))==len(visits),'nonsimple walk')
   need(all(b==c for (a,b),(c,d) in zip(visits,visits[1:]+visits[:1])),'unclosed loop')
   paths.append(tuple(v[a] for a,b in visits))
  rings.append(paths)
 need(seen==set(range(len(v)))and set(edges)==set(refs),'unused topology')
 for k,x in refs.items():
  need(len(x)==1 or len(x)==2 and x[0][0]!=x[1][0]and x[0][1]==-x[1][1],'non-manifold edge')
 return refs,rings
def components(keys,refs):
 blocks=[{i}for i in range(len(keys))]
 for pairs in refs.values():
  if len(pairs)!=2:continue
  (i,_),(j,_)=pairs
  if keys[i]!=keys[j]:continue
  x=next(s for s in blocks if i in s);y=next(s for s in blocks if j in s)
  if x!=y:x.update(y);blocks.remove(y)
 return blocks
def trim(o,boxes,refs,rings):
 E=o['edges'];hole=[];arcids=[];nodes=list(map(tuple,o['vertices']))
 for k,r in E.items():
  a,b=[nodes[i]for i in r['ends']];p=r['plane']
  if p[2]==[1]:
   need(tuple(map(tuple,p))==tuple(line(a,b))and (a[0]==b[0])!=(a[1]==b[1]),'nonlinear edge')
  else:hole.extend([a,b]);arcids.append(k)
 need(len(arcids)==4,'circle incomplete')
 c=(min(p[0]for p in hole)+max(p[0]for p in hole))/2
 need(c in (H,F(3,8)),'unproved circle')
 cir={}
 for k in arcids:
  edge=tuple(map(tuple,E[k]['plane']))
  i=next((j for j in range(4)if tuple(arc(c,j))==edge),None)
  need(i!=None and i not in cir and len(refs[k])==1 and refs[k][0][1]==-1,'conic mismatch')
  cir[i]=k
 # Recover the concave hole independent of face order, cut order, and ring starting index.
 small=[path for paths in rings for path in paths[1:]if len(path)==6]
 need(len(small)==1,'missing L')
 p=small[0];a=min(x for x,y in p);b=min(y for x,y in p);d=(max(x for x,y in p)-a)/2
 L=(a,b,d)
 need(a>F(1,20)and b>0 and d>0 and max(a,b)+2*d<=F(3,16),'unsupported L')
 # Exact rectangle tiling. Each facet below is verified by its *oriented boundary chain*.
 right=(A,F(2),O,A);left=(O,A,O,A);upper=(O,A,H,A)
 extra=set(boxes)-{right}
 need(len(set(boxes))==len(boxes)and right in boxes,'register tiling')
 if extra=={left}:cuts=[]
 elif extra=={upper,(O,A,O,H)}:cuts=[H]
 else:
  u=min(r for l,r,s,t in extra);v=min(t for l,r,s,t in extra)
  need(0<u<F(1,20)and F(3,16)<v<R,'cut channel')
  need(extra=={upper,(O,A,v,H),(O,u,O,v),(u,A,O,v)},'nonconforming tiles')
  cuts=[H,v,u]
 def boundary(j):
  parts=defaultdict(Counter);curves=Counter()
  def addline(x,y,wt):
   if x==y:return
   i=0 if x[0]!=y[0]else 1
   need(x[1-i]==y[1-i],'line axis')
   line=parts[i,x[1-i]];line[x[i]]+=wt;line[y[i]]-=wt
  def cycle(P,wt):
   for x,y in zip(P,P[1:]+P[:1]):addline(x,y,wt)
  net=o['faces'][j]
  for loop in net['loops']:
   for e,s,pc in loop:
    x,y=[nodes[i]for i in E[e]['ends']]
    if e in arcids:curves[e]+=s
    else:addline(x,y,s)
  l,r,s,t=boxes[j]
  # Subtract the oriented perimeter of the box. Add back a known concavity or hole.
  cycle([(l,s),(r,s),(r,t),(l,t)],-1)
  if l==1:cycle([(F(7,4),F(3,4)),(2,F(3,4)),(2,1),(F(7,4),1)],1)
  if l<=a and a+2*d<=r and s<=b and b+2*d<=t:
   cycle(trim_points(L),1);need(any(set(x)==set(trim_points(L))for x in rings[j][1:]),'hole loop')
  if l==0 and r==1 and t>=H:
   if t==H:
    for i in (2,3):curves[cir[i]]+=1
    addline((c+R,H),(c-R,H),1)
   elif s==H:
    for i in (0,1):curves[cir[i]]+=1
    addline((c-R,H),(c+R,H),1)
   else:
    for e in cir.values():curves[e]+=1
  need(not any(curves.values())and all(not any(v.values())for v in parts.values()),'oriented coverage')
  need(len(rings[j])==1+int(l<=a and a+2*d<=r and s<=b and b+2*d<=t)+int(boxes[j]==left),'ring count')
 for j in range(len(boxes)):boundary(j)
 # Exclude phantom crossings/T-junctions, retraced edges, and illegal curve fragments.
 for k,e in E.items():
  if k in arcids:continue
  x,y=[nodes[i]for i in e['ends']]
  lo,hi=[min(s,t)for s,t in zip(x,y)],[max(s,t)for s,t in zip(x,y)]
  need(all(z==x or z==y or not all(s<=t<=u for s,t,u in zip(lo,z,hi)) for z in nodes),'hanging vertex')
  near=tuple(max(l,min(h,t))for l,h,t in zip(lo,hi,[c,H]))
  need((near[0]-c)**2+(near[1]-H)**2>=R*R,'line traverses removed disk')
  for i,j in refs[k]:
   Lx,Ux,Ly,Uy=boxes[i]
   need(Lx<=lo[0]<=hi[0]<=Ux and Ly<=lo[1]<=hi[1]<=Uy,'outside box')
  for tag,q in E.items():
   if tag==k or tag in arcids:continue
   x2,y2=[nodes[i]for i in q['ends']]
   need({x,y}!={x2,y2},'duplicate physical edge')
   if x[0]==y[0]and x2[1]==y2[1]:
    need(not(lo[1]<x2[1]<hi[1]and min(x2[0],y2[0])<x[0]<max(x2[0],y2[0])),'crossing')
 return c,L,cuts
def hull(rows):
 p=sorted(set(map(tuple,rows)))
 if len(p)<=1:return p
 def chain(z):
  s=[]
  for r in z:
   while len(s)>=2:
    a,b=s[-2:];cross=(b[0]-a[0])*(r[1]-a[1])-(b[1]-a[1])*(r[0]-a[0])
    if cross>0:break
    s.pop()
   s.append(r)
  return s
 return chain(p)[:-1]+chain(p[::-1])[:-1]
def region(o):
 need(o['units']=='um'and o['frame']==100000 and o['latent']=='one common simplex'and o['orientation']=='up','protocol')
 refs,rings=common_edges(o);faces=o['faces'];keys=list(map(gkey,faces))
 boxes=[axis_cuts(f['register'])for f in faces]
 c,L,cuts=trim(o,boxes,refs,rings)
 blocks=components(keys,refs)
 blocks.sort(key=lambda b:min(boxes[i][0]for i in b));need(len(blocks)==2,'unmerged or different support')
 desc=[];group={}
 for j,block in enumerate(blocks):
  x=min(boxes[i][0]for i in block);y=max(boxes[i][1]for i in block)
  need(x==j,'support positions');desc.append(fit(keys[next(iter(block))],x,y))
  for i in block:group[i]=j
 need(len(desc[0][2])==len(desc[1][2]),'not a shared input simplex')
 weights=list(zip(desc[0][2],desc[1][2]))
 seam=[];split=[];bound=[]
 for tag,inc in refs.items():
  edge=o['edges'][tag];indices=[]
  for i,s in inc:
   j=group[i];indices.append(j)
   actual=[list(map(tuple,v))for v in edge['xyz']]
   need(actual==[list(t)for t in edge_formula(edge['plane'],j,desc[j])],'edge xyz')
  if len(indices)==1:bound.append(tag)
  elif len(set(indices))==1:split.append(tag)
  else:seam.append(tag)
 def interval(tag):
  x,y=[o['vertices'][i]for i in o['edges'][tag]['ends']]
  return (min(x[0],y[0]),max(x[0],y[0]))if x[1]==y[1]==H else None
 spans=sorted(x for x in map(interval,split)if x is not None)
 need(spans==([(O,c-R),(c+R,A)]if cuts else []),'missing hole interval')
 need(all(all(o['vertices'][i][0]==1 for i in o['edges'][tag]['ends'])for tag in seam),'false seam')
 # A baseline retaining the raw untrimmed net is deliberately sensitive to restriction.
 rawkeys=[str(f['net'])for f in faces]
 return dict(c=c,L=L,boxes=boxes,groups=[sorted(s)for s in blocks],weights=weights,hull=hull(weights),
   supports=[r[:2]for r in desc],anatomy=dict(artificial=split,physical=seam,rim=bound,hole_diameter=spans),
   topology=[len(faces),len(o['edges']),len(o['vertices']),sum(len(f['loops'])for f in faces)],
   raw_key_regions=len(components(rawkeys,refs)),cuts=cuts)
if __name__=='__main__':
 data=load(sys.argv[1]if len(sys.argv)>1 else 'Dev30.json')
 print([region(x)['topology']for x in data[:6]])
