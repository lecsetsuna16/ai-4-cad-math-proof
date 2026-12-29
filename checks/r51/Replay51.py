"""Read-only inputs. Recreate the derived evidence in a fresh temporary directory."""
from pathlib import Path
from time import perf_counter
import sys,subprocess,tempfile,json,hashlib
root=Path(__file__).resolve().parent
def call(script,*args,quiet=False):
    c=[sys.executable,'-B','-S','-E','-X','utf8',script,*args]
    return subprocess.run(c,cwd=root,check=True,stdout=subprocess.PIPE if quiet else None).stdout
def main():
    if not __debug__:raise RuntimeError('no optimized execution')
    t=perf_counter()
    print('Python',sys.version.split()[0],flush=True)
    call('input/Check-Seam-Jets.py')
    call('input/round50/input/CheckChord.py')
    call('input/round50/Audit50.py')
    print('prior regression seconds',round(perf_counter()-t,3),flush=True)
    with tempfile.TemporaryDirectory(dir=root,prefix='test51-') as temp:
        call('Build51.py',temp)
        src=root/'evidence';out=Path(temp)
        files=sorted(p.name for p in src.glob('*.json'))
        assert len(files)==11 and files==sorted(p.name for p in out.glob('*.json'))
        for f in files:
            assert (src/f).read_bytes()==(out/f).read_bytes(),f
            print(f,(src/f).stat().st_size,hashlib.sha256((src/f).read_bytes()).hexdigest(),flush=True)
        call('Audit51.py',temp)
        p=json.loads(call('Policy51.py','evidence/Network51.json','1/5','1/100','3/32',quiet=True))
        assert p['shell']['solid'] and p['glued']
        assert sum(x['exact']=='G2' for x in p['decisions'].values())==9
    print('R51 full replay PASS. seconds',round(perf_counter()-t,3))
if __name__=='__main__':main()
