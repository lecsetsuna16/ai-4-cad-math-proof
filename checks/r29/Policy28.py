"""One published chart, no access to a witness, label, answer file, or controller state outside this protocol."""
from Chart28 import *
def mval(P,h,k):
 a=P['bands'][h];x=F(k,P['K']*a['C'])
 return val(read(a['m']),x,0)/val(read(a['den']),x,0)
def floorcut(P,h,z):
 a=P['bands'][h]
 l,r=0,a['C']*P['K']
 assert mval(P,h,l)<=z<mval(P,h,r)
 while r-l>1:
  k=(l+r)//2
  if mval(P,h,k)<=z:l=k
  else:r=k
 return l
def probe(P,ask):
 Y=P['Y'];H=P['guard']
 left=floorcut(P,0,-Y);right=floorcut(P,0,Y)+1
 def cut(k):return -Y if k==left else Y if k==right else mval(P,0,k)
 l,r=left,right
 log=[];rounds=0
 def get(h,k):
  i,j=index(P,h,k)
  result=ask(i,j)
  assert len(result)==3 and all(type(t)==int for t in result)and result[1:]==[0,0]
  log.append([rounds,i,j,result])
  return result[0]>P['bands'][h]['t']
 while r-l>1:
  rounds+=1;k=(l+r)//2
  if get(0,k):r=k
  else:l=k
 k0=floorcut(P,1,cut(l)-H);k1=floorcut(P,1,cut(r)+H)+1
 rounds+=1
 a=get(1,k0);b=get(1,k1)
 assert not (a and not b)
 label='fail'if a else 'pass'if not b else 'review'
 keep={index(P,0,i)for i in (l,r)if left<i<right}
 packet=[x[1:]for x in log[:-2]if tuple(x[1:3])in keep]+[x[1:]for x in log[-2:]]
 assert len(log)<=P['budget'] and len(packet)<=4
 return label,log,packet
