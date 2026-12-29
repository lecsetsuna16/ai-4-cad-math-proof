"""Illustrative payload for two four-component nets with 7+16 bits per scalar."""
from Proof54 import *
def table():
    rows=['p,q,inputs,unique,selected,min_amp,wire_B,shared_index_and_decoder_B,whole_certificate_B']
    for f in sorted((root/'evidence').glob('row-*.json'))+[root/'input/Proof72.json']:
        d=json.loads(f.read_bytes());p,q=d.get('degrees',[7,5])
        shared=json.dumps([d['selection'],d['decoder']],separators=(',',':')).encode('ascii')
        m=len(d['selection'])
        rows.append(','.join(map(str,[p,q,(p+1)*(q+1),(p+q+1)**2,m,d['old_opt'],23*m,len(shared),f.stat().st_size])))
    return '\n'.join(rows)+'\n'
if __name__=='__main__':
    s=table();print(s)
    f=root/'evidence/fees.csv'
    if 'save' in sys.argv:f.write_bytes(s.encode('ascii'))
    else:assert f.read_bytes()==s.encode('ascii')
