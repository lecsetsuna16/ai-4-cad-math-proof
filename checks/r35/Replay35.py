"""Offline full reproduction. Run from a new copy. No third-party imports.
The archived early prototype is not executed. Python 3.11 or later, -O forbidden."""
import os,sys,subprocess,hashlib,json,zipfile
from pathlib import Path
from time import perf_counter
if not __debug__:raise RuntimeError("assertions required")
os.chdir(Path(__file__).resolve().parent)
with zipfile.ZipFile('Design35.zip') as z:
    for name in ['Sheet35.json','Rules35.md','Core35.py','Intervals35.py']:
        assert z.read(name)==Path(name).read_bytes()
start=perf_counter()
for cmd in ['Width35','Core35','Graph35','Intervals35','Eliminate35','Locate35','Batch35',
            'Transfer35','Lift35','Post35','Reuse35','Check35 --full']:
    t=perf_counter();p,*opts=cmd.split()
    r=subprocess.run([sys.executable,'-B','-E','-X','utf8',p+'.py',*opts],capture_output=True,encoding='utf8')
    if r.returncode:print(r.stdout,r.stderr);raise RuntimeError(cmd)
    print('PASS',cmd,round(perf_counter()-t,3),'s',flush=True)
    print(r.stdout.strip(),flush=True)
print('elapsed',round(perf_counter()-start,2),'s')
