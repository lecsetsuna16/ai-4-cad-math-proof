"""Registered variant rules. Synthetic, not an industrial holdout."""
from pathlib import Path
from fractions import Fraction as F
import json,random,copy
def main():
 R=random.Random(330127)
 base=json.loads(Path("Dev33.json").read_text(encoding="utf8"))[0];out=[]
 for i in range(6):
  d=copy.deepcopy(base);S=d['pieces']
  if i<4:
   d['R']=F(R.randint(12,20),100);d['circle_x']=[F(R.randint(41,49),100),F(R.randint(50,57),100)]
   d['W_y']=F(R.randint(25,75),100)
   d['rho_um']=R.randint(8,32)*10;d['eta_um']=F([50,60,80,100][i],1000)
   d['reserve_um']=R.randint(7,16)*100
   S[0][0]=F(R.choice([7,9]),16)
   # Shift support widths and rotate the amplitude scales, but no coordinates for the desired sensors.
   for j,w in enumerate(S):
    w[1]=R.choice([F(7,80),F(3,32),F(23,256)])
    if j>0:
     m=[(F(13,10),F(7,10)),(F(4,5),F(6,5)),(F(1),F(19,20)),(F(23,20),F(4,5))][i][j-1]
     for terms in w[2:]:
      for k in range(1,5):terms[k]=F(terms[k])*m
   R.shuffle(S)
   # Independently flip latent coordinates, including the product.
   for j in [2,3]:
    if R.randrange(2):
     for w in S:
      for terms in w[2:]:
       for k in [j,4]:terms[k]=-F(terms[k])
  if i==4:
   d['mesh_max']=3;d['R']=F(9,50);d['rho_um']=120;d['eta_um']=F(3,50)
  if i==5:
   S[1][2][3]=F(1,10**9) # trace cross-talk is an exact nonzero
  out.append(d)
 Path('Cases33.json').write_text(json.dumps(out,indent=1,default=str),encoding='utf8')
if __name__=='__main__':main()
