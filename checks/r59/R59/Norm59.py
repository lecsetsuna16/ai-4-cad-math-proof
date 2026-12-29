"""All identities in integer or rational arithmetic. A small differentiable encoder instance,
not a numerical attempt to prove the topological theorem."""
from fractions import Fraction as Q
from math import comb
from itertools import product
from pathlib import Path
import json
def bern(n,x):return [comb(n,i)*x**i*(1-x)**(n-i) for i in range(n+1)]
def eval2(H,x,y):
    return sum(z*a*b for r,a in zip(H,bern(7,x)) for z,b in zip(r,bern(5,y)))
def issue():
    # A nonnegative interior mode, and its exact opposite, missed by 47 control slots.
    i,j=3,2
    R=Q(6)/(bern(7,Q(i,7))[i]*bern(5,Q(j,5))[j])
    H=[[R if (u,v)==(i,j) else Q(0) for v in range(6)] for u in range(8)]
    # 5 by 4 tiles with two open rectangular holes, choose pivot in a retained tile
    slots=[(u,v) for u,v in product(range(5),range(4)) if (u,v) not in [(1,1),(3,2)]]
    return dict(degrees=[7,5],grid=[5,4],panels=slots,plus=H,minus=[[-z for z in row] for row in H],
                witness=[Q(i,7),Q(j,5)],subdivisions=[8192,4096])
if __name__=='__main__':
    Path(__file__).with_name('heights.json').write_text(json.dumps(issue(),default=str),encoding='ascii')
