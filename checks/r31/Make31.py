"""Generator, no instrument replies or latent design in the public problem."""
from fractions import Fraction as F
from pathlib import Path
import json,random,sys
def job(g=1,r=1,eta=200,contract='hard',radius=F(1,4),K=[24,20],reserve=1000,maxbits=11,bounds=[F(4,5),F(8,5)]):
 return dict(radius=radius,K=K,bounds=bounds,centres=[F(1,2),F(3,8)],delta=1,reserve=reserve,gamma=F(g,1000),rho=F(r),eta=F(eta,10**6),max_bits=maxbits,contract=contract,free='left-nine',tol=5)
def dev():
 return ([job(),job(contract='review'),job(r=0,eta=0),job(r=0,eta=0,contract='review')]+
 [job(g=g)for g in (F(1,2),2,5,10)]+[job(r=r)for r in (F(1,2),2,4)]+
 [job(eta=e)for e in (0,500,1200)]+[job(bounds=[F(4,5),F(17,20)]),job(bounds=[F(6,5),F(7,5)])])
def hold():
 R=random.Random(310131)
 return [job(contract=k,radius=F(d,256),K=[F(R.randint(95,97),4),F(R.randint(78,82),4)])for d in [65,68,71]for k in ['hard','review']]
if __name__=='__main__':
 frozen='--frozen'in sys.argv
 Path('Public31.json'if frozen else 'Dev31.json').write_text(json.dumps(hold()if frozen else dev(),indent=1,default=str),encoding='utf8')
