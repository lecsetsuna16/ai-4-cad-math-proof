"""Shared protocol and online receiver. Use previously verified packets only.
The decoder uses integer replies, no seed or offline answers."""
from Wire32 import decode
import json,sys
from fractions import Fraction as F
from pathlib import Path
tags=['pass','review','reject']
def pack(tree,coords):
 if isinstance(tree,str):return format(tags.index(tree),'02b')
 ix=coords.index(tuple(F(x) for x in tree['q']))
 children=tree['children']
 assert len(children)<16 and ix<4
 return '11'+format(ix,'02b')+format(len(children),'04b')+''.join(
    format(int(k)%16,'04b')+pack(v,coords)for k,v in children.items())
def unpack(s):
 index=0
 def take(i):
  nonlocal index
  out=int(s[index:index+i],2);index+=i;return out
 def parse():
  n=take(2)
  if n<3:return tags[n]
  j=take(2);children={}
  for _ in range(take(4)):
   u=take(4);u=u if u<8 else u-16
   assert u not in children
   children[u]=parse()
  return j,children
 a=parse()
 assert index==len(s)
 return a
def packet(tree,chart):
 bits=chart['head']
 coords=list(decode(bits)[4].values())
 return {'map':bits,'rule':pack(tree,coords)}
def query(data,history):
 r,p,b,scale,landmarks,nt=decode(data['map'])
 state=unpack(data['rule'])
 for v in history:
  if type(state)==str or v not in state[1]:return dict(result='incompatible')
  state=state[1][v]
 if type(state)==str:return dict(result=state)
 (x,y),q=list(landmarks.items())[state[0]]
 u,w=int(x),int(y*r)
 return dict(next='Z',column=u,strip=w,local=[x-u,y*r-w],registered=q,depth=b)
def main():
 if sys.argv[1:]==['--make']:
  raw=lambda n:json.loads(Path(n).read_text(encoding='utf8'))
  rows=[packet(t,c)for t,c in zip(raw('Tree32.json'),raw('Maps32.json'))]
  print([(len(x['map']),len(x['rule']))for x in rows])
  Path('Packet32.json').write_text(json.dumps(rows,indent=1),encoding='utf8')
  return
 P=json.loads(Path('Packet32.json').read_text(encoding='utf8'))[int(sys.argv[1])]
 print(json.dumps(query(P,list(map(int,sys.argv[2:]))),default=str))
if __name__=='__main__':main()
