from pathlib import Path
import csv,json
from fractions import Fraction as F
if not __debug__:raise RuntimeError
def run():
    rows=[]
    def add(task,b,n,m,sharp,code=True):
        bits=4+(2*b+7)*m if code else None
        rows.append(dict(task=task,depth=b,min_depth_proved=int(sharp),N_low=n,N_high=m,
                        reply_bits=6*m if code else 'real',explicit_bits=bits,
                        explicit_bytes=(bits+7)//8 if code else None,synced_bits=4+6*m if code else None))
    Z=json.loads(Path('Ring41.json').read_bytes())
    for row in Z['menu']:
        z=row['case'];b=row['level'];n=row['asks'];add(z,b,n,n,z!='large_shared')
        assert rows[-1]['explicit_bits']==row['explicit']
    assert Z['grids']==[[3,48,'4/5'],[4,176,'1/5']]
    add('stationary_2d',4,1,176,True)
    add('ring_f_second_bound',8,9,9,False)
    add('ring_f_second_bound',4,9,16,True)
    R=json.loads(Path('Strips41.json').read_bytes())
    for p in R:
        q=p['b']==7
        add('L_chord_quantized' if q else 'L_chord_real',p['b'],len(p['packing']),p['asks'],True,q)
    with open('Costs41.csv','w',encoding='utf8',newline='')as f:
        a=csv.DictWriter(f,fieldnames=rows[0].keys());a.writeheader();a.writerows(rows)
    for t in rows: print(*t.values())
if __name__=='__main__':run()
