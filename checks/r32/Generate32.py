"""Fixed family perturbations; no stored locations, true weights, replies or labels."""
import json,random
from fractions import Fraction as F
from pathlib import Path
def main():
 r=random.Random(320128);A=[]
 for i,e in enumerate([12,22,75,5,110,320]):
  D=F(r.randrange(382,394),100);q=F(r.randrange(61,76),100)
  z=dict(A=r.randrange(44,48),T=F(r.randrange(108,116),100),q=q,g=q-F(r.randrange(4,26),100),h=q-F(r.randrange(1,12),100),
    D=D,limit='21/1000',gamma='1/50',centers=[F(r.randrange(46,56),100),F(r.randrange(34,45),100)],radius=F(r.randrange(20,29),100),
    eta_nm=e,rho_um=r.randrange(4,16)*25,reserve_um=r.randrange(9,16)*100,contract='hard',b=3,maxstretch=16)
  A.append(z)
 Path('Cases32.json').write_text(json.dumps(A,indent=1,default=str),encoding='utf8')
if __name__=='__main__':main()
