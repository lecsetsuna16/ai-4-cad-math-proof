"""Run the sealed cases, writing only to an empty output directory."""
from pathlib import Path
import sys,json
from time import perf_counter
from fractions import Fraction as F
import Prior52,Inverse52,Shell52,Validate52,Cover52,Collar52,Codec52,Reuse52,Delta52,Hit52
def build(out):
    out.mkdir(exist_ok=True);assert not list(out.iterdir())
    def wr(key,v):
        (out/(key+'52.json')).write_bytes(Shell52.wire(v)+b'\n')
    def mark(label):
        print(label,round(perf_counter()-t,3),flush=True)
    t=perf_counter();wr('Prior',Prior52.old());mark('R51')
    d=json.loads((Path(__file__).resolve().parent/'input'/'Proposed52.json').read_bytes())
    wr('Inverse',[Inverse52.bounds(r) for r in d]);mark('inverse')
    g=Shell52.build();z=Shell52.controls()
    wr('Network',g);wr('Opposite',z)
    wr('Topology',dict(check=Validate52.check(g),controls=Validate52.cases(g,z)))
    wr('Collar',Collar52.gen());mark('network')
    trees=[]
    for um,c,n,trim in [(40,3,8,True),(40,13,8,True),(40,13,4,False),(80,3,8,True),(80,13,8,True),
                         (80,25,8,True),(90,13,8,True),(95,25,8,True),(95,25,9,True),(90,25,8,True)]:
        r=Cover52.solve(g,F(um,1000),n,c,trim)
        print('cover',um,c,n,trim,r['visits'],r['leaves'])
        trees.append(r)
    wr('Covers',trees)
    mark('cover')
    M,I,S,A,Z=Codec52.decoder()
    wr('Decoder',dict(indices=I,single=S,full=A))
    calc=Codec52.main()
    for j,r in enumerate(calc['rows']):
        if (r['T']==0 and r['places']==16) or (r['T'] and (r['mode'],r['places']) in [('both',16),('source',20)]):
            buf=bytearray()
            assert Codec52.do(r['mode'],r['places'],r['T'],r['skew'],True,packet=buf)==r
            name='Wire52-%02d.bin'%j
            (out/name).write_bytes(buf);r['payload']=name
    wr('Codec',calc)
    header={r['payload']:dict(word=r['places']+(30 if r['T'] else 7),rows=r['rows_per_face'],mode=r['mode'],T=r['T'],places=r['places']) for r in calc['rows'] if 'payload' in r}
    wr('Header',dict(packets=header,fmt='R52-1'))
    skeleton=Shell52.build()
    for k in ('north','south'):del skeleton['faces'][k]['H']
    wr('Skeleton',skeleton)
    wr('Crossing',Hit52.cases());mark('precision')
    wr('Reuse',Reuse52.examples(g,trees[-1]));wr('Delta',Delta52.all_cases())
    mark('total seconds')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    build(Path(sys.argv[1]))
