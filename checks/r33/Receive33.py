"""Shared small receiver for the development 4-bit physical menu.
Paid scalar order L, R, chosen middle. Nominal target and truth are not inputs.
"""
import json,sys
from fractions import Fraction as F
from pathlib import Path
def sites(header):
 k=int(header[:3],2)
 assert k in (3,4)and len(header)==3+k*12
 z=[]
 for i in range(k):
  q=header[3+12*i:15+12*i]
  a=[F(int(q[j:j+2],2),4)for j in (0,2)]
  b=[F(int(q[j:j+4],2),16)for j in (4,8)]
  z.append([a,b])
 return z
def encode():
 data=json.loads(Path('Charts33.json').read_text(encoding='utf8'))
 p=json.loads(Path('Policy33.json').read_text(encoding='utf8'))
 cells=[0]*25
 for x,y,r,*v in p['table']:
  assert 0<=x<=4 and 0<=y<=4
  if r=='read':
   assert 5-x-y==v[1]
   val=3+v[0]
  else:val={'pass':1,'reject':2}[r]
  cells[5*x+y]=val
 out=[]
 for i,item in enumerate(data):
  s=str(i)+'0101'
  if i:s+=''.join(format(c,'03b')for c in cells)
  out.append(dict(header=item['header'],rule=s))
 Path('Packet33.json').write_text(json.dumps(out,indent=1),encoding='utf8')
def reply(packet,hist):
 k=sites(packet['header']);s=packet['rule'];goal=int(s[1:5],2)
 def ask(i):return {'next':'Z','short':k[i][0],'registered':k[i][1]}
 if len(hist)>3 or any(n<-6 or n>6 for n in hist):return {'result':'invalid'}
 if len(hist)<2:return ask(0 if not hist else -1)
 j=1
 if s[0]=='1':
  if not all(0<=n<=4 for n in hist[:2]):return {'result':'invalid'}
  h=5+3*(5*hist[0]+hist[1])
  cell=int(s[h:h+3],2)
  if cell<3:return {'result':['invalid','pass','reject'][cell]if len(hist)==2 else 'invalid'}
  j=cell-2
 if len(hist)==2:return ask(j)
 return {'result':'pass'if sum(hist)<=goal else 'reject'}
if __name__=='__main__':
 if sys.argv[1:]==['--make']:encode()
 else:
  d=json.loads(Path('Packet33.json').read_text(encoding='utf8'))
  print(json.dumps(reply(d[int(sys.argv[1])],list(map(int,sys.argv[2:]))),default=str))
