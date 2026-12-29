"""Rebuild the case files in a fresh directory and run the separate verifier and stripped receiver."""
from pathlib import Path
import sys,hashlib,time,tempfile,subprocess
here=Path(__file__).resolve().parent
def call(file,d):
    subprocess.run([sys.executable,'-B','-E','-S','-X','utf8',file,str(d)],cwd=here,check=True)
if __name__=='__main__':
    if not __debug__ or sys.version_info<(3,11):raise RuntimeError('normal Python >=3.11 required')
    print('Python',sys.version.split()[0],flush=True)
    t=time.perf_counter()
    with tempfile.TemporaryDirectory(dir=here,prefix='proof52-') as q:
        dest=Path(q);ref=here/'evidence'
        call('Build52.py',dest)
        assert sorted(x.name for x in dest.iterdir())==sorted(x.name for x in ref.iterdir())
        for x in sorted(ref.iterdir()):
            b=(dest/x.name).read_bytes()
            assert b==x.read_bytes(),x.name
            print(x.name,len(b),hashlib.sha256(b).hexdigest(),flush=True)
        call('Audit52.py',dest)
        call('Read52.py',dest)
        print('R52 exact replay PASS',round(time.perf_counter()-t,3),flush=True)
