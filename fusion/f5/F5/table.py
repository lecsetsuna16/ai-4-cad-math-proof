"""Reproducible storage and geometric evidence ledger."""
from pathlib import Path
from collections import Counter
from netcheck import read,R
from io import StringIO
import csv,sys
def text(q):
    f=R(q);m=10**9;a=-((-f*m)//1)
    return f'{a//m}.{a%m:09d}'
def ledger(path):
    w=StringIO();c=csv.writer(w,lineterminator='\n')
    c.writerow('fixture,degree,cp,nonempty_spans,truncated_terms,scalar_jump_segments,active,order,xy_projection,trim_status,ring_count,events_incidence,topology_leaves,A,B,B_cp,C,C_segments,C_um_up,symmetric_difference_uv_area_up,registration,registration_upper_um_up,max_extracted_num_bits,max_extracted_den_bits,input_B,record_B'.split(','))
    for p in sorted((path/'inputs').glob('*.json')):
        target=path/'certs'/p.name
        d=read(target);b=d['base'];s=d['source'];M=d['trim']
        j=M.get('parts',{});t=M.get('topology',{})
        B=d['B'];C=d['C'];r=d['registration'];h=r.get('native',r);a=r.get('requested',{})
        knots=[R(v)for f in b['blocks']for row in f['H']for v in row]
        cp=B.get('cp','/'.join(str(k['cp'])for k in B.get('atlas',[])))
        u=a.get('upper_um',a.get('proof',{}).get('upper_um'))
        c.writerow([p.stem,'x'.join(map(str,b['degree'])),len(s['controls'])*len(s['controls'][0]),
            len(b['blocks']),len(b['terms']),len(b['jumps']),len(h.get('active',[])) if 'active'in h else '',h.get('min_order'),
            b['status']['embedding'],M['status'],len(s.get('loops',[])),sum(len(q['events'])for q in j.get('trace',[])),t.get('segments',''),
            d['A'],B['status'],cp,C['status'],C.get('proof',{}).get('segments',''),
            text(C['position_um']) if 'position_um'in C else '',text(C['lost_and_extra_uv_area'])if 'lost_and_extra_uv_area'in C else '',
            a.get('status',h['status']),text(u) if u is not None else '',
            max(v.numerator.bit_length()for v in knots),max(v.denominator.bit_length()for v in knots),p.stat().st_size,target.stat().st_size])
    return w.getvalue().encode()
if __name__=='__main__':
    with Path(sys.argv[2]).open('xb')as f:f.write(ledger(Path(sys.argv[1])))
