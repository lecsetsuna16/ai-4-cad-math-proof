"""Regenerate every mathematical artifact in this directory. Python 3.11+ stdlib.
Timings include interpreter startup and local I/O. No downloads."""
from pathlib import Path
from subprocess import run
from time import perf_counter
import sys,json,os
if not __debug__: raise RuntimeError('need assertions')
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'.')
from Choose34 import put
from Generate34 import cases
put('Inputs34.json',cases())
programs=['Critical34','Unify34','Choose34','Lab34','Project34','Circuits34',
          'Paths34','Extra34','Weights34','Tickets34','Check34']
total=perf_counter()
for pr in programs:
    start=perf_counter()
    r=run([sys.executable,'-B','-I','-X','utf8','-c',
           'import sys,runpy;sys.path.insert(0,".");runpy.run_path("'+pr+'.py",run_name="__main__")'],
           capture_output=True,encoding='utf8')
    if r.returncode:
        print(r.stdout,r.stderr);raise RuntimeError(pr)
    print('PASS',pr,'%.3f s'%(perf_counter()-start),flush=True)
    if pr in ('Critical34','Lab34','Check34','Circuits34'):print(r.stdout.strip(),flush=True)
print('elapsed %.3f s'%(perf_counter()-total))
