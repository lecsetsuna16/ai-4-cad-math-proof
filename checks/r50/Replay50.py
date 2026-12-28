"""Full local rebuild in a temporary directory. Standard library, no downloads."""
from pathlib import Path
from time import perf_counter
from tempfile import TemporaryDirectory
import sys,subprocess,os,json
from Plot50 import render
from xml.etree import ElementTree as ET
from Decode50 import request,load
home=Path(__file__).resolve().parent

def call(*args):
    t=perf_counter()
    subprocess.run([sys.executable,'-B','-E','-S','-X','utf8',*args],cwd=home,check=True)
    print(args[0], 'wall seconds',round(perf_counter()-t,3),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('do not turn off checks')
    call('input/CheckChord.py')
    with TemporaryDirectory(dir=home,prefix='tmp50-') as p:
        d=Path(p)
        call('Build50.py',d)
        snapshot=lambda y:{e.name:e.read_bytes() for e in y.iterdir() if e.is_file()}
        A=snapshot(d);assert A==snapshot(home/'evidence') and len(A)==12
        table=json.loads(A['Expanded50.json'])
        for k in ('T','M','R'):
            g=load(k,d)
            for i,row in enumerate(table[k]):
                for j,side in enumerate(('lo','hi'),1):
                    assert [list(map(str,a)) for a in request(g,i,side)['homogeneous_mm']]==row[j]
        s=render(d);ET.fromstring(s)
        assert s.encode()==(home/'Figure-50.svg').read_bytes()
        call('Audit50.py',d)
        call('CheckExtras50.py',d)
        print('PASS: 12 files and SVG rebuilt. All 34 on-demand triangles agree.')
