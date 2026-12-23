"""One-command exact replay. Rebuild public results in an isolated directory.
No third-party package, network or external CAD service required."""
from pathlib import Path
import sys,subprocess,hashlib,gzip,tempfile,zipfile,json,platform,time,shutil
if not __debug__:raise RuntimeError('assertions required')
src=Path(__file__).resolve().parent
def main():
    print('Python',platform.python_version(),'stdlib, assertions enabled',flush=True)
    freeze=src/'Frozen37.zip'
    assert hashlib.sha256(freeze.read_bytes()).hexdigest()=='0ce1ec64fec8c5b75cdf1f761c8cb47a763af657ae64e6f8983894f7ac3fdb48'
    with zipfile.ZipFile(freeze)as z:
        for f in z.namelist():assert z.read(f)==(src/f).read_bytes()
    print('PASS frozen files')
    expected=['Sum37.json','BaseTrees37.json','ShellTrees37.json','Variants37.json','Pricing37.json',
      'Drift37.json','Prices37.csv','AllPaths37.json.gz','Examples37.json','Proof37.json',
      'Witness37.json','Cores37.json','FirstSplit37.json','Receiver37.json']
    with tempfile.TemporaryDirectory(prefix='public37-') as name:
        base=Path(name)
        for s in list(src.glob('*.py'))+[src/f for f in
          ['Seven37.lean','Panel36.json','Sheet35.json','Sharp36.json','Shell37.json','Base37.json']]:
            shutil.copyfile(s,base/s.name)
        def launch(p,*args):
            t=time.perf_counter()
            run=subprocess.run([sys.executable,'-B','-E','-X','utf8',p+'.py',*args],cwd=base,
                          capture_output=True,encoding='utf8')
            if run.returncode:
                print(run.stdout,run.stderr);raise RuntimeError(p)
            print(p,'seconds %.3f'%(time.perf_counter()-t),flush=True)
            if p!='FirstSplit37':print(run.stdout.strip(),flush=True)
            return run.stdout
        for n in ['Sum','Geometry','Policy','Variants','Drift','Audit','Meter','CheckShell','Core','FirstSplit','Receive']:
            launch(n+'37')
        for args,status in [(('--left','2'),'ask'),(('J1=1','M4=5,X1=0,R=1'),'pass'),
                            (('M1=5,M4=-1',),'reject'),(('X1=1','X2=1'),'conflict')]:
            v=json.loads(launch('Ask37','Shell37.json',*args))
            assert v['status']==status
        for f in expected:
            def load(q):
                b=(q/f).read_bytes()
                if f.endswith('.json'):return json.loads(b)
                if f.endswith('.gz'):return json.loads(gzip.decompress(b))
                return b.decode('utf8').splitlines()
            assert load(base)==load(src),f
        print('PASS',len(expected),'regenerated results compared. R36 table is a comparison input only.')
if __name__=='__main__':main()
