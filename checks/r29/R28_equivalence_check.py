"""Probe only Discover28.py's model/basis/rank steps in the official first-run archive.
Python 3.11+, assertions on. Run: python -B R28_equivalence_check.py PATH/First-28.zip
The archive must match the published digest. No tests use the hidden answer key or change upstream files.
"""
import hashlib, json, sys, tempfile, zipfile, itertools
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
if not __debug__:raise ValueError("enable assertions")
source=Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='0205cd6d8711090c47dfcb6f582b391f686a3e5808e42c6c5825809997f63642'
def scale_or_cancel(poly,cancel=False):
    # Exact multiplication or synthetic division at v=-1, for each coefficient in u.
    p={(i,j):F(a) for i,j,a in poly}
    q={}
    for i in sorted(set(k[0] for k in p)):
        at=F(0)
        for j in range(1+max(b for a,b in p if a==i)+int(not cancel)):
            t=p.get((i,j),F(0))
            y=t-at if cancel else t+at
            if y:q[i,j]=y
            at=y if cancel else t
        if cancel and at:raise ValueError('not divisible by 1+v')
    return [[i,j,str(x)] for (i,j),x in sorted(q.items())]
def change(z,cancel=False):
    a=dict(z)
    for k in ('base','denominator'):a[k]=scale_or_cancel(z[k],cancel)
    a['columns']={k:[scale_or_cancel(col,cancel) for col in cols]for k,cols in z['columns'].items()}
    return a
with tempfile.TemporaryDirectory() as td:
    path=Path(td)
    with zipfile.ZipFile(source) as z:
        for name in ['R28_public.json','Discover28.py','Poly28.py']:(path/name).write_bytes(z.read(name))
    sys.path.insert(0,td)
    import Discover28 as d
    p=path/'R28_public.json'
    original=json.loads(p.read_text(encoding='utf8'))
    def test(obj,model):
        p.write_text(json.dumps(obj),encoding='utf8')
        stage='model'
        try:
            m=d.model(model)
            stage='basis'; m=d.basis(m)
            stage='rank_test';r=d.rank_test(m)
            return str(r['minimum_arc_rank'])
        except Exception as exc:
            return stage+' '+type(exc).__name__+' '+str(exc)
    modified=change(original)
    cancelled=change(modified,True)
    assert cancelled==original
    for name,cols in original['columns'].items():
        normal=test(original,name)
        print(name,'rank',normal)
        counts=Counter()
        for perm in itertools.permutations(range(4)):
            case={**original,'columns':{name:[cols[i] for i in perm]}}
            counts[test(case,name)]+=1
        print(name,'permutations (rank only)',dict(counts))
        print(name,'multiply all numerators and denominator by 1+v:',test(modified,name))
        print(name,'cancel common factor:',test(cancelled,name))
        assert test(cancelled,name)==normal
