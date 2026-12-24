"""New, declared test menus only. Offline table lookup by instrument settings, never by a source ID.
A generator accepts a current answer and returns the next pair of registered indices.
On exhaustion, StopIteration.value is the terminal action."""
from fractions import Fraction as F
import json
from pathlib import Path
from itertools import product
def setup(name,b):
    p,=[z for z in json.loads(Path('Plans40.json').read_bytes()) if z['name']==name and z['b']==b]
    j=json.loads(Path('Jobs40.json').read_bytes())
    job,=[z for z in j[p['kind']]if z[0]==name]
    return p,job,F(j['tau_um'])
def receive(name,b):
    p,r,t=setup(name,b)
    if p['N']is None:return 'impossible'
    if p['kind']=='meter':
        L,g,e,w,h,d,k=map(F,r[1:-1]);gmode=r[-1]=='review'
        def threshold(t):
            x=t+e+w
            return min(2**int(k)-1,max(0,round(x/d)))if d else x
        low=threshold(t-g);high=threshold(t)if gmode else low
    else:high=low=0
    unsure=False
    for a in product(p['X']['probes'],p['Y']['probes']):
        v=yield a
        if v>high:return 'reject'
        if v>low:unsure=True
    return 'review'if unsure else'pass'
def trace(name,b,reply):
    p,r,t=setup(name,b);n=2**b
    z=receive(name,b);rows=[];y=None
    try:
        while True:
            i,j=z.send(y);y=reply(F(i*4,n),F(j*2,n))
            rows.append((i,j,str(y)))
    except StopIteration as stop:
        return dict(name=name,b=b,decision=stop.value,replies=rows,calls=len(rows))
if __name__=='__main__':
    # Only this evaluation block knows the physical high patch and the perturbations.
    # A safe core can answer 1 at any point within eta of it.
    E=F(1,32);d=F(1,32)
    def core(x,y):return int(x<=1+E or x>=F(7,2)-E)
    def shifted(x,y):
        # Optional disconnected square at x=2.75,y=1.75, minimum guaranteed confirmations.
        return max(core(x,y),int(max(abs(x-F(11,4)),abs(y-F(7,4)))<F(1,4)-d-E))
    def low(x,y):return F(23,5)
    def peak(x,y):
        # Last corner peak, same low-end shared calibration in every observation.
        return max(F(23,5),F(27,5)-2*max(4-x,2-y))
    z=[trace('main',5,k)for k in (core,shifted)]+[trace('real',4,k)for k in (low,peak)]
    assert [r['decision'] for r in z]==['pass','reject','pass','reject']
    print([(r['decision'],r['calls'])for r in z])
    Path('Trace40.json').write_text(json.dumps(z,indent=1),encoding='utf8')
