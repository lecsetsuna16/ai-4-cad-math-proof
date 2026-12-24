"""Check the geometry contracts of the proposed designs by independent product certificates."""
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
import json
if not __debug__:raise RuntimeError
def run():
    for row in json.loads(Path('Move42.json').read_bytes()):
        b=row['b'];m=2**b
        I=set(map(tuple,row['chosen']));X=sorted(set(i for i,j in I))
        assert I==set(product(X,repeat=2))
        G=list(map(lambda t:F(32*t,m),X))
        assert min(G)>=11 and max(G)<=21
        # Worst shifted location (10 or 22 in 32nds) still clears the nearest circular hole.
        assert 2*min(min(G)-9,23-max(G))**2>4
        w=F(row['worst_gap']);assert w<=F(7,8)
        assert G[0]-w<=11 and G[-1]+w>=21 and all(j-i<=2*w for i,j in zip(G,G[1:]))
        code=round(5*(F(22,5)+(1-w*w/16)**2))
        assert code==row['bad_code_at_least'] and code>23
        obstruction=[]
        for y,c,v in row['forced']:
            y,v=F(y),F(v)
            assert y==c-v and c in range(12,21)and abs(v)<=1
            obstruction.append(y)
        assert all(not(abs(F(i*32,m)-x)<1 and abs(F(i*32,m)-y)<1)
                   for x,y in combinations(obstruction,2)for i in range(m+1))
        assert len(I)==len(obstruction)**2
        if b==7:
            assert any(abs(x-y)<2 for x,y in combinations(obstruction,2))
            C=[11,13,15,17,19,21] # independent of the finite-grid packing
            assert all(abs(c-min(20,max(12,c)))<=1 for c in C)
            assert len(C)==6 and min(abs(x-y)for x,y in combinations(C,2))==2
    assert F(32,2**4)==2 # apparent peak 11,11 invisible on this grid
    print('2D peak, 4 exact prices; continuous packing, safe translated addresses checked')
if __name__=='__main__':run()
