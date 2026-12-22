"""Example fixed-width protocol. Encoding and cost checks, no CAD backend required."""
from Maps26 import *
from Policy26 import probe
import struct,gzip,json
class Stream:
 def __init__(self):self.value=self.bits=0
 def put(self,n,k):
  assert type(k)==int and 0<=k<(1<<n)
  self.value=(self.value<<n)|k;self.bits+=n
 def take(self,n):
  assert self.bits>=n
  self.bits-=n;v=self.value>>self.bits
  self.value-=v<<self.bits
  return v
def header(name,b):
 T=design(name)
 # MC26, type, per-coordinate depth, locator, 3 components, 4 bits each,
 # tie rule, pilot count, family version, five 32-bit words.
 return struct.pack('>4s8B5I',b'MC26',{'promise':1,'review':2,'mesh':3}[name],
  T.p,b,3,4,0,0,1,1,10**7,32,int(T.s*10**9),1300 if name=='mesh'else T.C)
def parse(h):
 assert len(h)==32
 _,n,p,b,*_=struct.unpack('>4s8B5I',h)
 nm={1:'promise',2:'review',3:'mesh'}[n]
 assert h==header(nm,b)and b in ((0,32) if n==3 else (0,30,32))
 return design(nm),b
def offline(j,sync):
 T,b=parse(header(j['name'],j['bits']))
 wire=Stream()
 for _,i,k,ans in j['log']:
  if not sync:wire.put(T.p,i);wire.put(T.p,k)
  for v in ans:wire.put(4,v%16)
 size=wire.bits;events=[]
 def get(i,k):
  if not sync:assert (i,k)==(wire.take(T.p),wire.take(T.p))
  return [(wire.take(4)+8)%16-8 for _ in range(3)]
 result,events=probe(T,get)
 assert events==j['log']and result==j['decision'] and wire.bits==0
 return size
def run():
 jobs=json.loads(gzip.decompress((ROOT/'Receipts-26.json.gz').read_bytes()))
 for j in jobs:
  assert offline(j,True)==12*len(j['log'])
  assert offline(j,False)==(12+2*j['p'])*len(j['log'])
 print('PASS both wire encodings',len(jobs),'jobs, fixed recipe 32 bytes')
 for n in ['promise','review','mesh']:
  print(n,header(n,32 if n=='mesh'else 30).hex())
if __name__=='__main__':run()
