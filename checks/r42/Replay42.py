"""Offline service. Each subprocess has just a public plan and a path of paid codes."""
from pathlib import Path
import json,sys,subprocess,time
def run():
    rows=[]
    for z in json.loads(Path('Nets42.json').read_bytes())['cases']:
        for g in z['truth']:
            a=[str(z['k']),str(z['b'])]+list(map(str,g['codes']))
            r=json.loads(subprocess.check_output([sys.executable,'-B','-E','-S','Receiver42.py']+a))
            assert (r['decision']=='pass')==(g['source_max']=='9/2')
            print(a[:2],r['decision'],len(r.get('leaves',[])),r.get('test_location'))
            rows.append(dict(k=z['k'],b=z['b'],codes=g['codes'],result=r))
    ordered=json.loads(Path('Plan42.json').read_bytes());T=next(a for a in ordered if a['k']==1 and a['b']==2)
    for h,expected in [('4.6','pass'),('5.4','reject')]:
        v=json.loads(subprocess.check_output([sys.executable,'-B','-E','-S','Receiver42.py','--real','1','2']+[h]*T['n']))
        assert v['decision']==expected
    Path('Replay42.json').write_text(json.dumps(rows,indent=1),encoding='utf8')
if __name__=='__main__':run()
