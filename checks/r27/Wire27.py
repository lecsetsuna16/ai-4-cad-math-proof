"""Run receiver causally on an ordered bit stream. Only already committed prices.
Labels and reference archives are used outside the online controller."""
import struct,csv,gzip
from Project27 import ask_A
from Probe27 import *
from Joint27 import bounds,signs
from itertools import combinations
def head(key):
 # Common protocol v1: 8-byte code and 24 bytes template parameters, no hidden inputs.
 if key=='A':fields=[0,13,30,512,7168,1,7,17,32,68,90,100]
 else:
  P=fetch(key);a,c=P['bands']
  fields=[1,P['p'],P['b'],P['K'],P['g'],P['part'],P['w'],int(2*a['t']),int(2*c['t']),1,2,0]
 return struct.pack('>8s12H',b'W27UV001',*fields)
def deploy(b):
 tag,*a=struct.unpack('>8s12H',b)
 assert tag==b'W27UV001'
 if not a[0]:assert b==head('A');return None
 # Decode without source/plan-key assumptions. Derive the same deterministic
 # configuration directly in the shared chart library.
 from Atlas27 import band
 _,p,t,K,g,part,w,first,second,code,version,zero=a
 assert (code,version,zero)==(1,2,0)
 N=2**p;m=N//g;room=N-3*m
 C=room*part//8-K+1 if part else 65535//K
 left=C+K-1;R=room-left-K+1
 x,y=[band(N,t,K,c,F(h,2),w)for h,c in [(first,C),(second,R)]]
 alpha=F(5,2*K)
 off=[m+x['pad'],2*m+left+y['pad']]
 H=[(0,F(0))]
 for index,r in zip(off,[x,y]):
  k=r['pad']
  H.extend([(index-k,r['l']-k*r['delta']),(index+r['C']+k-1,r['r']+k*r['delta'])])
 H.append((N,F(1)))
 d=y['first']-x['last'];guard=x['err']+y['err']+G/1000
 assert d>0 and (x['gap']+y['gap']+x['err']+y['err']+guard)<d*G
 return dict(p=p,b=t,K=K,w=w,g=g,part=part,alpha=alpha,knots=H,first_column=off,
             bands=[x,y],threshold_gap=d,guard=guard,budget=x['slots'].bit_length()+2)
def transmit(log,p,sync):
 payload=''
 for _,i,j,a in log:
  if not sync:payload+=format(i,f'0{p}b')+format(j,f'0{p}b')
  for t in a:
   assert -8<=t<8
   payload+=format(t%16,'04b')
 return payload
def receive(header,bitstream,sync):
 P=deploy(header);p=13 if P==None else P['p']
 data=iter(bitstream)
 def get(n):return int(''.join(next(data)for k in range(n)),2)
 def reply(i,j):
  if not sync:assert (get(p),get(p))==(i,j)
  return [(get(4)+8)%16-8 for k in range(3)]
 z=ask_A(reply)if P==None else ask_B(P,reply)
 assert next(data,None)==None
 return z
def save(n,t):(D/n).write_text(json.dumps(t,indent=1,default=str)+'\n',encoding='utf8')
def demo():
 out=[];records=json.loads(gzip.decompress((D/'History-27.json.gz').read_bytes()))
 for r in records:
  log=r['log'];key=r['plan'];p=r['p']
  if r['group']=='B' and key=='17-10000' and r['case']<2:
   traces={}
   for sync in (False,True):
    msg=transmit(log,p,sync)
    result=receive(head(key),msg,sync)
    assert result==(r['decision'],log,r['packet'])
    traces['sync' if sync else'explicit']=msg
   pair=next(list(a)for a in combinations(r['packet'],2)if r['decision']in signs(key,bounds(key,list(a))))
   out.append(dict(header_hex=head(key).hex(),**traces,shortest=pair,bounds=bounds(key,pair),label=r['decision'],log=log))
  if key!='A':
   s=transmit(log,p,True)
   assert receive(head(key),s,True)==(r['decision'],log,r['packet'])
  elif r['case']<3:
   assert receive(head(key),transmit(log,p,False),False)==(r['decision'],log,r['packet'])
 save('Example-27.json',out)
 # Full-transcript ambiguity of physical parameters. Both answers to the task are identical.
 pairs=[]
 for shift in (F(0),F(-1,100),F(1,100)):
  amp=F(1,10)if not shift else F(6,100)
  P=fetch()
  def trajectory(x):
   vals=[3+x+shift,F(0),2-x]
   def f(i,j):return [round(dot(row(*address(P,i,j)),vals)),0,0]
   return vals,ask_B(P,f)
  s,L=trajectory(-amp);t,J=trajectory(amp)
  assert L==J
  pairs.append(dict(one=s,two=t,plan='15-10000',decision=L[0],points=L[1]))
 save('Unseen-27.json',pairs)
 print('PASS transcripts, 2 packets, 3 nonunique source pairs')
def costs():
 with (D/'Cases-27.csv').open(encoding='utf8')as f:rows=list(csv.DictReader(f))
 vals=[]
 for n,k,p,cap,baseline in [('A','A',13,28,52),('B','14-100000',14,21,79),('B','15-10000',15,19,79),('B','17-10000',17,18,79)]:
  q=[r for r in rows if r['group']==n and r['plan']==k]
  ref=json.loads((D/('R27_mixed.json'if n=='A'else 'R27_single.json')).read_text())['cases']
  oldprice=sum(h['n'if n=='A'else'calls']for h in ref)
  for tag in ['explicit','sync']:
   size=(2*p+12 if tag=='explicit'else 12)
   refsize=(38 if n=='A'else 42)if tag=='explicit'else 12
   difference=baseline*refsize-size*cap
   realized=sum(int(r[tag])for r in q)
   vals.append([n,k,tag,len(q),cap,size*cap,baseline*refsize,difference,256,difference-256,
                256//difference+1,realized,oldprice*refsize-256-realized])
 with (D/'Cost-27.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.writer(f);w.writerow(['family','plan','scheme','cases','cap','bit_cap','old_cap','gap','extra_header','net1','first_strict','bits_cases','net_cases']);w.writerows(vals)
 print(vals)
if __name__=='__main__':demo();costs()
