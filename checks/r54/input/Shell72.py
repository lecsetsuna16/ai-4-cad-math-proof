"""Run in the R53 package provided by theory. Invoke with the path to R53."""
import sys,json
from pathlib import Path
from fractions import Fraction as Q
if not __debug__:raise RuntimeError('Assertions required')
r=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(r))
import Rate53 as C,Domain53,Topology53,Atlas53,Ray53,Check53
d=json.loads(Path(__file__).with_name('Proof72.json').read_bytes())
I=d['selection']
L=dict(indices=I,decoder=[[(I.index(i),Q(y)) for i,y in row] for row in d['decoder']],opt=Q(d['old_opt']))
wire=C.encode('pick',16,L)
assert len(wire)==1656
H=C.decode('pick',16,L,wire)
g=C.load('Skeleton')
P=Topology53.dock(g,H)
A=Domain53.Atlas(g,H)
z=Atlas53.solve(A,7)
a=Ray53.annulus(A,g,H)
assert not z['unknown'] and a['outward']
B=Domain53.Atlas(g,H)
pc=[next(e['pc'] for e in h if e['edge'].endswith('0')) for h in g['faces']['north']['loops']]
v=[Check53.curve(e,Q(1,2)) for e in pc]
B.point=Check53.evalnet(dict(g['faces']['north'],H=H[0]),*[sum(l)/2 for l in zip(*v)])
B.anchor=(Q(1,2),Q(1,2));B.sense=-1
Check53.replay(B,json.loads(C.pack(dict(profile=P,ray=a,tree=z))))
E=Q(5)*(L['opt']/2**17+Q(1,2**41))/(1-L['opt']/2**17-Q(1,2**41))
print('R53 synchronized shell, 72 rows at 16 fractional bits, 1656 bytes: PASS.')
print('Endcap bound um (using R53 separation lemma)',float(Q('105.5348')-2000*E))
