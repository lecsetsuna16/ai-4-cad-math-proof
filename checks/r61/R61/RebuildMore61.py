"""Alternative minimizers used in the small enumeration. Run on a separate writable copy."""
from Blend61 import *
for q,items in ((2,[1]),(3,[1,2]),(4,[1,2])):
    P=json.loads((root/f'cuts{q}.json').read_bytes())['proposals']
    for i in items:
        g=make(q,P[i])
        if g is None:raise ValueError(('proposal inconclusive',q,i))
        (root/f'blend{q}-{i}.json').write_text(json.dumps(g,default=str,separators=(',',':')),encoding='ascii')
