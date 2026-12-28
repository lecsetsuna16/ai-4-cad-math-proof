"""One-shot rebuild + second verifier. Standard library. No network or other round."""
import sys,subprocess,tempfile,time
from pathlib import Path

root=Path(__file__).resolve().parent
def call(name,*args):
    then=time.perf_counter()
    p=subprocess.run([sys.executable,'-E','-B','-S','-X','utf8',name,*args],
                     cwd=root,check=True,stdout=subprocess.PIPE,encoding='utf-8')
    print(p.stdout,end='')
    print(name,"seconds",round(time.perf_counter()-then,4))
    return p.stdout

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    upstream=call('Check48.py')
    assert (root/'Origin48.txt').read_text(encoding='utf-8').strip()==upstream.strip()
    with tempfile.TemporaryDirectory(dir=root,prefix='rep48_') as td:
        call('Build48.py',td)
        expected={p.name:p.read_bytes() for p in (root/'evidence').glob('*.json')}
        got={p.name:p.read_bytes() for p in Path(td).glob('*.json')}
        assert len(expected)==7 and got==expected
        call('Audit48.py',td)
        print('PASS: 7 exact JSON outputs regenerated,',sum(map(len,got.values())),'bytes')
