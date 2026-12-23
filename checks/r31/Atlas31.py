"""Build a physical-UV lookup chart by stellar subdivision of fixed sectors.
It never moves the two real panels. No source-side geometric IDs or answers.
"""
from Robust31 import *
from copy import deepcopy
corners=[(O,O),(A,O),(A,A),(O,A)]
middle=(H,H)
def cross(t):
 a,b,c=t;return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def fan(bound,p):
 return [(a,b,p)for a,b in zip(bound,bound[1:]+bound[:1])]
def sub(q,p):return tuple(x-y for x,y in zip(q,p))
def norm(t,v):
 a,b,c=t;x,y=sub(b,a);w,h=sub(c,a)
 s=sub(v[1],v[0]);r=sub(v[2],v[0])
 return max((abs(h*i-y*j)+abs(x*j-w*i))/cross(t)for i,j in zip(s,r))
def radius(z,q):
 l,h=0,U
 while l+1<h:
  m=(l+h)//2
  if safe(z,q,[0,1],F(m)-z['reserve']-z['rho']):l=m
  else:h=m
 return l
def boundary(slot):
 if slot==4:return corners
 if slot>=5:
  a=(slot-5)*H
  return [(a,O),(a+H,O),(a+H,A),(a,A)]
 return list(fan(corners,middle)[slot])
def source(slot):
 if slot==4:return middle
 if slot>=5:return ((slot-5)*H+H/2,H)
 B=boundary(slot)
 return tuple((middle[i]+(B[0][i]+B[1][i])/2)/2 for i in range(2))
def option(z,g,slot):
 a=g['side'];x,y=g['xy'];point=(x-a,y)
 B=boundary(slot);src=source(slot)
 V=fan(B,point)
 if min(map(cross,V))<=0:return None
 T=fan(B,src);stretch=max(max(norm(t,v),norm(v,t))for t,v in zip(T,V))
 if stretch>16:return None
 return dict(g,dial=src,slot=slot,stretch=stretch,safe_radius_um=radius(z,g['xy']))
def chart(z,K,level):
 keys=list(level['best'])
 if len(keys)!=len(level['counts']):return
 bank={};b=level['b']
 for id in keys:
  hits=search(z,int(id[0]),id[1:],b)[0]
  col={}
  for row in hits:
   x,y=row['xy'];x-=row['side']
   for slot in range(7):
    i=(row['side'],slot)
    if i in col and col[i]['slack']>row['slack']:continue
    c=option(z,row,slot)
    if not c:continue
    i=(c['side'],slot)
    if i not in col or (-c['safe_radius_um'],c['stretch'],c['xy'])<(-col[i]['safe_radius_um'],col[i]['stretch'],col[i]['xy']):col[i]=c
  if not col:return
  bank[id]=list(col.values())
 plans=[]
 for pick in product(*(bank[id]for id in keys)):
  loc={(c['side'],c['slot'])for c in pick}
  if len(loc)!=len(keys):continue
  if any(any(a==i and s>=5 for a,s in loc) and any(a==i and s<5 for a,s in loc)for i in [0,1]):continue
  if any((i,4)in loc and sum(a==i for a,_ in loc)>1 for i in [0,1]):continue
  p=1 if all(v==4 for _,v in loc)else 2
  plans.append((-min(c['slack']for c in pick),p,-min(c['safe_radius_um']for c in pick),max(c['stretch']for c in pick),pick))
 if not plans:return
 _,p,d,s,pick=min(plans,key=lambda t:t[:4])
 return dict(b=b,p=p,stretch=s,safe_radius_um=-d,ask=dict(zip(keys,pick)),J=K['J'],
             slack=min(c['slack']for c in pick),n=len(pick))
def render(plan,a):
 items={c['slot']:(c['xy'][0]-a,c['xy'][1])for c in plan['ask'].values()if c['side']==a}
 if 4 in items:return list(zip(fan(corners,middle),fan(corners,items[4])))
 triangles=[]
 if any(s>=5 for s in items):
  for j in (5,6):
   B=boundary(j);src=source(j)
   triangles.extend(zip(fan(B,src),fan(B,items.get(j,src))))
  return triangles
 for j,t in enumerate(fan(corners,middle)):
  if j not in items:triangles.append((t,t));continue
  B=list(t)
  src=tuple((middle[i]+(B[0][i]+B[1][i])/2)/2 for i in range(2))
  triangles.extend(zip(fan(B,src),fan(B,items[j])))
 return triangles
def render_eval(plan,panel,q):
 ans=set()
 for t,v in render(plan,panel):
  m=[cross((q,t[(i+1)%3],t[(i+2)%3]))/cross(t)for i in range(3)]
  if min(m)<0:continue
  ans.add(tuple(sum(x*y for x,y in zip(m,axis))for axis in zip(*v)))
 assert len(ans)==1
 x,y=ans.pop()
 return x+panel,y
def build(z,r):
 if not r.get('common_b'):return []
 plans=[]
 for level in r['levels']:
  if level['b']<r['common_b']:continue
  p=chart(z,r,level)
  if not p:continue
  for c in p['ask'].values():
   assert tuple(c['xy'])==render_eval(p,c['side'],c['dial'])
  plans.append(p)
 return plans
def header(P):
 # Bits (MSB first). Schema, cached chart, J and all thresholds. Each endpoint is an interior dyadic.
 b=P['b'];p=P['p'];j=P['J']['p']
 def word(x,n):
  assert type(x)==int and 0<=x<2**n
  return format(x,'0%db'%n)
 def coord(v,n):
  assert v*2**n==int(v*2**n)
  return word(int(v*2**n),n)
 stream=word(1,3)+word(b,4)+word(p-1,1)+word(int(P['n']==4),1)+word(j,3)+word(P['J']['centered_code'],1)
 stream+=''.join(coord(x,j)for x in P['J']['xy'])
 for key,g in sorted(P['ask'].items()):
  stream+=word(g['side'],1)+word(g['slot'],3)+word(g['cut'],4)
  stream+=coord(g['xy'][0]-g['side'],b)+coord(g['xy'][1],b)
 return stream
def decode(stream):
 i=0
 def get(n):
  nonlocal i
  t=int(stream[i:i+n],2);i+=n;return t
 assert get(3)==1
 b=get(4);p=1+get(1);review=get(1);j=get(3)
 J=dict(centered_code=get(1),xy=[F(get(j),2**j)for _ in range(2)],p=j)
 keys=sorted(str(i)+s for i in range(2)for s in (('hi','lo')if review else ('hard',)))
 ask={}
 for k in keys:
  a=get(1);slot=get(3);cut=get(4)
  q=[a+F(get(b),2**b),F(get(b),2**b)]
  dial=source(slot)
  ask[k]=dict(side=a,slot=slot,cut=cut,xy=q,dial=dial)
 assert i==len(stream)
 return dict(b=b,p=p,J=J,ask=ask,n=len(keys))
def run(stream,qual,zread,adaptive=True):
 P=decode(stream);j=P['J']
 h=int(qual(j['xy'])!=j['centered_code'])
 log={}
 for k,c in P['ask'].items():
  if adaptive and int(k[0])!=h:continue
  q=render_eval(P,c['side'],c['dial'])
  assert q==tuple(c['xy'])
  log[k]=zread(c['side'],c['dial'],q)<=c['cut']
 if P['n']==2:return 'pass'if log[str(h)+'hard']else'reject'
 a=log[str(h)+'lo'];b=not log[str(h)+'hi']
 assert not (a and b)
 return 'pass'if a else 'reject'if b else 'review'
def main():
 allp=[]
 for i,(z,r) in enumerate(zip(load(sys.argv[1]),load(sys.argv[2]),strict=True)):
  options=build(z,r)
  for p in options:
   p['bits']=header(p)
   assert header(decode(p['bits']))==p['bits']
  print(i,[(p['b'],p['p'],p['safe_radius_um'],round(float(p['stretch']),4),len(p['bits']))for p in options])
  allp.append(options)
 dump(sys.argv[3],allp)
if __name__=='__main__':main()
