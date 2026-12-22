"""Public-only export. Requires the original public mathcad Python tree. No hidden panel index."""
import sys, json, gzip, math, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from celldir.online import create,local
from blindfield.rims import Grid,loop_channel,geometry,digest
from vectorcad.proof import local_basis
def load(s):
 return json.load(gzip.open(root/'results/blind20/tasks'/(s+'.json.gz'),'rt',encoding='utf8'))
def output(name,x):
 (HERE/name).write_bytes(gzip.compress(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
def mesh(v):
 charts=[]
 for k,p in enumerate(v.parts):
  B=local_basis(v,k,p.box)
  gcd=math.gcd(*(a for r in B for f in r for j,a in f))
  T=[[[[i,a//gcd] for i,a in f if a]for f in r]for r in B]
  assert all(a>0 for r in T for f in r for i,a in f)
  m,n=len(T)-1,len(T[0])-1
  assert len({sum(a for k,a in f)//(math.comb(m,i)*math.comb(n,j)) for i,r in enumerate(T)for j,f in enumerate(r)})==1
  charts.append([list(map(str,p.box)),T])
 return charts
start=time.perf_counter()
data={};geo={};bins={}
for packet,d in zip(load('visible'),load('fact'),strict=True):
 h=digest(packet)
 v=create(packet[:2]); k=geometry(packet)
 r=local(v,False,16)
 if not r['safe']and d:r=local(v,True,16)
 tag=('D' if r['method']=='group' else 'plain')if r['safe']else 'open'
 assert v.steps*5==6*v.t
 if k not in geo:
  g=dict(charts=mesh(v),periodic=[bool(a[2]) for a in packet[0][3:5]],T=packet[2])
  geo[k]=g
 if tag=='open' and 'addresses' not in geo[k]:
  cat=Grid(packet,loop_channel(packet[2],tuple(geo[k]['periodic'])),'cubic')
  geo[k]['addresses']=[a[2:] for a in cat.index['trim']['addresses']]
 data[h]=dict(geom=k,t=v.t,b=v.b,unit=v.unit,X=v.X,wscale=v.wscale,w=v.w,D=int(d),G=packet[0],W=packet[1],pre=tag,splits=r['work']['splits'])
 bins[tag]=bins.get(tag,0)+1
assert bins=={'D':36,'plain':24,'open':60} and len(data)==120
output('Public-20.json.gz',dict(geo=geo,jobs=data))
print(len(geo),bins,'seconds',time.perf_counter()-start)
