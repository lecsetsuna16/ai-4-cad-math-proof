"""Fresh, local replay. No internet, previous workspace, model or third-party packages."""
from pathlib import Path
from time import perf_counter
from tempfile import TemporaryDirectory
import subprocess,sys
from Plot49 import render
import xml.etree.ElementTree as ET
here=Path(__file__).resolve().parent
def execute(*args):
    t=perf_counter()
    subprocess.run([sys.executable,'-B','-S','-E','-X','utf8',*args],cwd=here,check=True)
    print(args[0],'wall seconds',round(perf_counter()-t,3),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    execute('calibration/CheckInterior.py')
    execute('calibration/Check49.py')
    with TemporaryDirectory(prefix='local49-',dir=here) as d:
        run=Path(d)
        execute('Build49.py',d)
        files=lambda x:{p.name:p.read_bytes() for p in x.iterdir() if p.is_file()}
        assert files(run)==files(here/'evidence') and len(files(run))==9
        assert render(run).encode()==(here/'Map-49.svg').read_bytes()
        ET.parse(here/'Map-49.svg')
        execute('Audit49.py',d)
        execute('CheckTransfer49.py',d)
        print('PASS: fresh rebuild. Nine data files and UV illustration identical.')
