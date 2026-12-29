"""Optional. Read only the previous ZIP, verify its hash, six lists and 252 separating directions."""
from Verify62 import Q,load,rows,bern,product,dot
from pathlib import Path
import sys,json,zipfile,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def check(path):
    if not __debug__:raise RuntimeError('assertions required')
    recorded=load('audit61')
    assert sha(path.read_bytes())==recorded['sha256']
    full=0
    with zipfile.ZipFile(path,'r') as z:
        assert recorded['printed'] in z.read('R61/README.txt').decode('utf-8').splitlines()
        for q,r in enumerate(recorded['counts'],2):
            data=z.read(f'R61/dual{q}.json')
            assert sha(data)==r['sha256']
            rec=json.loads(data);assert len(rec)==r['n']
            D,h=rows(2,q);seen=set()
            for u,v,V,G in rec:
                u,v=Q(u),Q(v);V=list(map(Q,V))
                assert 0<=u<=1 and 0<=v<=1 and len(V)==3*(q+1)
                value=dot(V,[x*y for x,y in product(bern(2,u),bern(q,v))])
                group={i for i,row in enumerate(D) if abs(dot(row,V))>h}
                assert value>1 and group and group==set(G) and not (group&seen)
                seen|=group
            full+=len(rec)
            print(q,len(rec),'directions reproduced')
    assert full==252
    print('audit R61 PASS',full)
if __name__=='__main__':check(Path(sys.argv[1]))
