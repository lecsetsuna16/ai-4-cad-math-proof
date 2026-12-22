"""Costed public codec. Model definitions, round-even and proof rules shared.
The receiver needs the 60-byte public chart and packed integer replies only.
Decoding the policy never calls the experimental selector or any source service.
"""
import struct,gzip,sys
from Discover28 import *
from Policy28 import probe,read_plan
from Chart28 import fan
N=32768;S=10**13
names=['B','C1','C2']
def encode(name,P):
 a,b=P['bands']
 head=struct.pack('>2sBBBBHHHHH',b'28',names.index(name),P['K'],int(2*a['t']),int(2*b['t']),P['beta'].denominator,a['I'],a['C'],b['I'],b['C'])
 bits=0
 for band in (a,b):
  for end in band['ends']:
   for x in end:
    assert 0<x<1 and S*x==int(S*x)
    bits=(bits<<44)|int(S*x)
 return head+bits.to_bytes(44,'big')
def decode(h):
 assert len(h)==60
 magic,id,K,t1,t2,D,i1,c1,i2,c2=struct.unpack('>2sBBBBHHHHH',h[:16])
 assert magic==b'28' and K%2 and t1%2 and t2%2 and t1<t2
 M=discover(names[id])
 H=K//2;beta=F(1,D);w=H*beta/N
 assert H<i1<i1+c1<i2<i2+c2<N-H
 bands=[];common=[];knots=[(0,(0,0))]
 bits=int.from_bytes(h[16:],'big')
 xy=[F((bits>>(44*k))%(1<<44),S)for k in reversed(range(8))]
 assert all(0<x<1 for x in xy)
 for k,(ii,cc,t)in enumerate([(i1,c1,t1),(i2,c2,t2)]):
  t=F(t,2)
  l,r=xy[4*k:4*k+2],xy[4*k+2:4*k+4]
  knots.extend([(ii,l),(ii+cc,r)])
  bands.append(dict(I=ii,C=cc,t=t,ends=[l,r]))
  assert all(min(x,y,1-x,1-y,y-x/4)>2*(w+F(1,2**34)) for x,y in (l,r))
 knots.append((N,(1,1)))
 L,J,T=fan(N,K,H,M.mu,beta,knots);assert max(L,J)<=10000
 for p in (M.P,M.R):
  a,b=[sum(val(p,*r['ends'][i])/val(M.N,*r['ends'][i])for r in bands)/2 for i in range(2)]
  common.append([F(round(x*S),S)for x in [(a+b)/2,(b-a)/(2*F(501,50000))]])
 rest=[c[2:]+[F(0)]*(4-M.n)for c in M.corners]
 masks=[1+dot(y,[v[1]for v in common])for y in rest]
 assert min(masks)>0
 Y=max(abs(c[1]-dot(y,[v[0]for v in common]))/t for c,y,t in zip(M.corners,rest,masks))
 noise=M.lip[2]*w+(5+sum(M.lip[:2]))/2**35
 errors=[];gains=[];step=[];ends=[]
 for band in bands:
  n,e,d,p,r,b=[line(f,*band['ends'])for f in (M.N,M.E,M.d,M.P,M.R,M.base)]
  f=sub(b,sc(d,band['t']));band.update(m=packed(f),den=packed(n))
  deriv=ratio(sub(mul(der(f),n),mul(f,der(n))),mul(n,n))
  assert deriv[0]>0
  ends.append(min(-val(f,0,0)/val(n,0,0),val(f,1,0)/val(n,1,0)))
  step.append(deriv[1]/(K*band['C']))
  gains.append(ratio(e,n))
  res=[sub(g,add(sc(n,u),sc(f,v)))for g,(u,v)in zip([p,r],common)]
  drift=max(magnitude(lin(res,y),n)for y in rest)
  errors.append((drift+noise*ratio(d,n)[1])/min(masks))
 gain=(gains[1][0]-max(0,gains[0][1]))/max(masks)
 guard=sum(errors)+gamma/1000
 assert ends[0]>Y and ends[1]>Y+guard and sum(step)+guard+sum(errors)<gain*gamma
 assert K*c1<=65536
 return names[id],dict(guard=guard,Y=Y,bands=bands,K=K,shift=H,budget=18)
def pack(log):
 assert all(-8<=x<=7 for row in log for x in row[3])
 return ''.join(format(x%16,'04b')for row in log for x in row[3])
def unpack(P,raw):
 pos=0
 def ask(i,j):
  nonlocal pos
  assert pos+12<=len(raw)
  x=[int(raw[k:k+4],2)for k in range(pos,pos+12,4)];pos+=12
  return [v if v<8 else v-16 for v in x]
 result=probe(P,ask)
 assert pos==len(raw)
 return result
def run():
 stream=get('Wire-28.json')
 for x in stream:
  name,P=decode(bytes.fromhex(x['header_hex']))
  v,path,packet=unpack(P,x['bits'])
  if '--test'in sys.argv:
   from Joint28 import vertex_bounds,decisions
   assert v in decisions(vertex_bounds(name,packet))
  print('receiver',name,v,len(path),'pack',packet)
def test():
 rows=json.loads(gzip.decompress((D/'Log-28.json.gz').read_bytes()))
 sample=[];worked=0
 for name in names:
  original=read_plan(name);h=encode(name,original)
  n,P=decode(h);assert n==name and P['guard']==original['guard']
  for z in rows:
   if z['family']!=name:continue
   assert unpack(P,pack(z['log']))==(z['decision'],z['log'],z['packet'])
   worked+=1
  for k,a in enumerate(get('Contrast-28.json')[name]['paths']):
   v,path,packet=unpack(P,pack(a['log']))
   assert v==a['decision'] and path==a['log']
   sample.append(dict(header_hex=h.hex(),bits=pack(a['log'])))
 dump('Wire-28.json',sample)
 print('PASS costed public codec',worked,'paths,',len(sample),'additional witnesses')
if __name__=='__main__':
 if '--test'in sys.argv:test()
 run()
